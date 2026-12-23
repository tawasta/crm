from odoo import models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    def _prepare_opportunity_quotation_context(self):
        # Used by every quotation button on the lead. The flag limits the
        # copying to quotations created from the lead
        quotation_context = super()._prepare_opportunity_quotation_context()
        quotation_context["copy_lead_chatter"] = True
        return quotation_context
