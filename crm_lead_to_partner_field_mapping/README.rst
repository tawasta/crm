.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

===============================================
CRM Lead: Configurable Field Mapping to Partner
===============================================

* Copies configured lead fields to a new partner created from the lead,
  e.g. with "New Quotation" > "Create a new customer".

  * Or, if the lead already has a customer, e.g. an application submitted by a
    signed-in portal user, the "Save Info to Contact" button on the lead copies the
    values to that customer and its company. A note on the lead chatter shows what
    was changed.

* Each mapping targets the parent company, the contact person itself, 
  both, or an invoice address. Invoice address mappings create an invoice address
  under the person. This can be used when an organization is paying a membership
  and you want to store it under the contact person in the hierarchy.

Configuration
=============
* Configure the mapping via CRM > Configuration > Customer Creation > Lead to Partner Fields.
* Mapped fields must be of the same type. Empty lead values are not
  copied, and a mapped value overrides the value set by core.
* "Existing Partners" sets how Save Info to Contact treats a field that already
  has a value: "Fill Empty Fields" (default), "Overwrite" or "Don't Update".
* To manage Company IDs for the invoice addresses, you can install
  ``l10n_fi_company_registry_invoice_addresses_are_companies``. Its
  "Suggest Company Invoice Address" setting also preselects that address
  on quotations.

Usage
=====
* Create new customers from lead after having configured the mappings.
* Or for a lead with a customer, review the lead and click "Save Info to Contact".

Known issues / Roadmap
======================
* Save Info to Contact never changes an existing invoice address, because
  invoices, orders and subscriptions point to it. If the person
  already has an invoice address with all the lead's invoice values, that address 
  is reused. Otherwise a new one is created (even if only one value differs).
* Commercial fields (e.g. Company ID) and address fields are not written to
  a contact person that belongs to a company, as Odoo takes them from the
  company.
* Odoo replaces the commercial fields (e.g. VAT, Company ID) of an invoice
  address with its parent's, unless the address is its own company.
  ``l10n_fi_company_registry_invoice_addresses_are_companies`` does this only
  when the invoice address mappings include a Company ID that differs from
  the parent's. Otherwise such invoice address mappings are lost, and each
  Save Info to Contact click creates a new invoice address.

Credits
=======

Contributors
------------

* Timo Talvitie <timo.talvitie@futural.fi>

Maintainer
----------

.. image:: https://futural.fi/templates/tawastrap/images/logo.png
   :alt: Futural Oy
   :target: https://futural.fi/

This module is maintained by Futural Oy
