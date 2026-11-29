from markupsafe import Markup

from odoo import _, models
from odoo.exceptions import UserError


class Lead(models.Model):
    _inherit = "crm.lead"

    def action_update_customer(self):
        self.ensure_one()
        if not self.partner_id:
            raise UserError(_("Set a customer on the lead to update it."))
        # An invoice or other address would get the company or contact values,
        # and existing invoice addresses must not change
        if self.partner_id.parent_id and self.partner_id.type != "contact":
            raise UserError(
                _(
                    "The lead's customer is an address. Set the person or "
                    "company as the customer to update it."
                )
            )
        updated_fields = self._update_customer(self.partner_id)
        self._log_customer_update(updated_fields)
        return True

    def _create_customer(self):
        customer = super()._create_customer()
        self._create_mapped_invoice_address(customer)
        return customer

    def _prepare_customer_values(self, partner_name, is_company=False, parent_id=False):
        values = super()._prepare_customer_values(partner_name, is_company, parent_id)
        partner_type = "company" if is_company else "contact"
        values.update(self._get_mapped_partner_values(partner_type))
        return values

    def _update_customer(self, customer):
        """Write the mapped lead values to an existing customer and its
        company, and add an invoice address under the customer

        :return: {partner: written field names} of the changed partners
        """
        self.ensure_one()
        no_partner = self.env["res.partner"]
        company = customer if customer.is_company else customer.parent_id
        contact = no_partner if customer.is_company else customer
        return {
            **self._update_mapped_partner(company, "company"),
            **self._update_mapped_partner(contact, "contact"),
            **self._create_missing_invoice_address(customer),
        }

    def _update_mapped_partner(self, partner, partner_type):
        """Write the mapped lead values to an existing partner

        :return: {partner: written field names}, or {} if nothing changed
        """
        if not partner:
            return {}
        values = self._get_mapped_partner_values(partner_type, partner)
        if partner_type == "contact" and partner.parent_id:
            # Odoo takes these from the company: commercial fields aren't synced
            # back, and the address is replaced when the company's changes
            # (res.partner._fields_sync)
            company_fields = partner._commercial_fields() + partner._address_fields()
            values = {
                name: value
                for name, value in values.items()
                if name not in company_fields
            }
        if not values:
            return {}
        # Before the write, as overrides may add fields to the values, e.g.
        # base_geolocalize resets the coordinates when the address changes
        field_names = list(values)
        partner.write(values)
        return {partner: field_names}

    def _create_missing_invoice_address(self, customer):
        """Create the lead's invoice address under an existing customer,
        unless the customer already has one with the same values. Existing
        invoice addresses are never changed, as invoices refer to them.

        :return: {invoice address: field names}, or {} if none was created
        """
        values = self._get_mapped_partner_values("invoice")
        if not values or self._find_mapped_invoice_address(customer):
            return {}
        invoice_address = self._create_invoice_address(customer, values)
        return {invoice_address: list(values)}

    def _find_mapped_invoice_address(self, customer):
        """Return the customer's invoice address that already has all the
        lead's invoice address values"""
        field_pairs = [
            (lead_field_name, partner_field_name)
            for lead_field_name, partner_field_name, __ in self._get_applied_mappings(
                "invoice"
            )
            if self[lead_field_name]
        ]
        invoice_addresses = customer.child_ids.filtered(
            lambda child: child.type == "invoice"
        )
        return invoice_addresses.filtered(
            lambda address: self._has_mapped_values(address, field_pairs)
        )[:1]

    def _has_mapped_values(self, partner, field_pairs):
        return all(
            partner[partner_field_name] == self[lead_field_name]
            for lead_field_name, partner_field_name in field_pairs
        )

    def _create_mapped_invoice_address(self, customer):
        """Create an invoice address under the customer, if the lead has
        values for the invoice address mappings"""
        values = self._get_mapped_partner_values("invoice")
        if not values:
            return self.env["res.partner"]
        return self._create_invoice_address(customer, values)

    def _create_invoice_address(self, customer, values):
        # Core doesn't take the company from the parent, and without one the
        # address would be visible in every company. A mapped company wins.
        return self.env["res.partner"].create(
            {
                "company_id": customer.company_id.id,
                **values,
                "parent_id": customer.id,
                "type": "invoice",
            }
        )

    def _get_mapped_partner_values(self, partner_type, existing_partner=None):
        """Return the configured lead field values for a partner

        :param partner_type: "company", "contact" or "invoice"
        :param existing_partner: the partner to update, so that each
            mapping's existing partner policy applies. None for a new partner.
        """
        self.ensure_one()
        values = {}
        for lead_field_name, partner_field_name, policy in self._get_applied_mappings(
            partner_type
        ):
            value = self[lead_field_name]
            # Keep the value prepared by core instead of overwriting it with
            # an empty one
            if not value:
                continue
            if existing_partner and not self._is_partner_value_updated(
                existing_partner, partner_field_name, value, policy
            ):
                continue
            lead_field = self._fields[lead_field_name]
            values[partner_field_name] = lead_field.convert_to_write(value, self)
        return values

    def _get_applied_mappings(self, partner_type):
        """Return the (lead field, partner field, existing partner policy)
        tuples of the active mappings that apply to the partner type"""
        partner_fields = self.env["res.partner"]._fields
        mappings = self.env["crm.lead.partner.field.mapping"]._get_active_mappings()
        # A field removed from the registry must not block the customer
        # creation or update
        return [
            (lead_field_name, partner_field_name, policy)
            for lead_field_name, partner_field_name, apply_to, policy in mappings
            if self._is_mapping_applied(apply_to, partner_type)
            and lead_field_name in self._fields
            and partner_field_name in partner_fields
        ]

    def _is_mapping_applied(self, apply_to, partner_type):
        # "Both" covers the company and the contact person, not the invoice
        # address
        if apply_to == "both":
            return partner_type != "invoice"
        return apply_to == partner_type

    def _is_partner_value_updated(self, partner, field_name, value, policy):
        current_value = partner[field_name]
        if policy == "skip" or current_value == value:
            return False
        return policy == "overwrite" or not current_value

    def _log_customer_update(self, updated_fields):
        if not updated_fields:
            self._message_log(
                body=_(
                    "Save Info to Contact: the contact already has the lead's values."
                )
            )
            return
        lines = [
            _(
                "%(partner)s: %(fields)s",
                partner=partner.display_name,
                fields=", ".join(
                    partner._fields[name]._description_string(self.env)
                    for name in field_names
                ),
            )
            for partner, field_names in updated_fields.items()
        ]
        body = Markup("<br/>").join([_("Customer updated from the lead:"), *lines])
        self._message_log(body=body)
