from odoo.addons.website_crm.controllers import website_form


class WebsiteForm(website_form.WebsiteForm):
    def insert_record(self, request, model, values, custom, meta=None):
        # The partner comes from the session, never from the submitted data.
        # A signed-in portal user applies for themselves, also when they
        # correct their email or phone on the form.
        if model.model == "crm.lead" and request.env.user._is_portal():
            self._link_lead_to_portal_user(request, values)
        return super().insert_record(request, model, values, custom, meta=meta)

    def _link_lead_to_portal_user(self, request, values):
        partner = request.env.user.partner_id

        # Check company first, as the lead accepts only a partner of its
        # own company
        lead_company_id = values.get("company_id") or request.website.company_id.id
        if partner.company_id and partner.company_id.id != lead_company_id:
            return

        values["partner_id"] = partner.id
