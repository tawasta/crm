.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

==========================================================
Website CRM: Always Link Lead to the Signed-in Portal User
==========================================================

* A lead created from a website form by a signed-in portal user is always
  linked to that user's own partner. By default Odoo links it only when the
  submitted email matches the partner's, and the phone matches too or is
  missing on either side.

  * An email or phone corrected on the form updates the user's partner when
    the form is submitted, the same as editing them in My Account.
  * Visitors who are not signed in, and signed-in internal users, keep Odoo's
    own behaviour.    

* Intended for situations where you are e.g. taking membership applications 
  from portal users who already have a contact, and you are saving the gathered
  form data to the contact records with ``crm_lead_to_partner_field_mapping`` module.


Configuration
=============
* None needed

Usage
=====
* Sign in as a portal user and submit a website form that creates a lead.

Known issues / Roadmap
======================
* Applies to every website form that creates a lead, e.g. also Contact Us.
  A form-based setting might be useful in the future.
* Assumes that a signed-in portal user submits the form for themselves.
* A user whose partner belongs to another company than the website's company 
  is not currently linked by this module, as the lead only accepts a partner 
  of its own company.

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
