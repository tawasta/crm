import re

from odoo import Command, api, models

# Images pasted into a message body are attachments shown in the body
INLINE_ATTACHMENT_ID = re.compile(r'data-attachment-id="(\d+)"')


class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        if self.env.context.get("copy_lead_chatter"):
            orders.filtered("opportunity_id")._copy_lead_chatter()
        return orders

    def _copy_lead_chatter(self):
        """Copy the comments and log notes of each order's opportunity"""
        # Searched as the current user: messages the user can't read
        # are left out instead of blocking the order creation
        messages = self.env["mail.message"].search(
            [
                ("model", "=", "crm.lead"),
                ("res_id", "in", self.opportunity_id.ids),
                ("message_type", "=", "comment"),
            ],
            order="id",
        )
        if not messages:
            return

        messages_by_lead = messages.grouped("res_id")
        vals_list = []
        for order in self:
            lead_messages = messages_by_lead.get(order.opportunity_id.id)
            if lead_messages:
                vals_list += order._prepare_lead_message_vals_list(lead_messages)

        # Messages created directly send no emails or notifications
        self.env["mail.message"].create(vals_list)

    def _prepare_lead_message_vals_list(self, messages):
        self.ensure_one()
        vals_list = messages.copy_data(
            {
                "model": self._name,
                "res_id": self.id,
                "record_company_id": self.company_id.id,
                # The parent message belongs to the lead
                "parent_id": False,
                "pinned_at": False,
                "starred_partner_ids": [],
                # Recipients could read the copy without access to the order
                "partner_ids": [],
                "attachment_ids": [],
            }
        )
        attachment_default = {
            "res_model": self._name,
            "res_id": self.id,
            # The copy must not be downloadable with the original's token
            "access_token": False,
        }
        for message, vals in zip(messages, vals_list, strict=True):
            # Own copies, so the order doesn't depend on the lead's attachments
            attachments = self._get_lead_message_attachments(message)
            vals["attachment_ids"] = [
                Command.create(attachment_vals)
                for attachment_vals in attachments.copy_data(attachment_default)
            ]
        return vals_list

    def _get_lead_message_attachments(self, message):
        """Attachments to copy: readable ones not already shown in the body"""
        # Inline images keep pointing to the lead's attachment
        inline_ids = {int(i) for i in INLINE_ATTACHMENT_ID.findall(message.body or "")}
        attachments = message.attachment_ids.filtered(
            lambda attachment: attachment.id not in inline_ids
        )
        # An unreadable attachment would block the order creation
        return attachments._filtered_access("read")
