.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

==============================
CRM Lead Chatter to Sale Order
==============================

* When a quotation is created from an opportunity's quotation buttons, the
  opportunity's comments, log notes and incoming emails are copied to the
  quotation's chatter, with their attachments.
* The copy is made once, when the quotation is created. Messages added to the
  opportunity later are not copied.
* Mass mailings and system notifications (stage changes, completed activities)
  are not copied.
* The copies keep their original author, date and visibility: log notes and
  email replies to them stay internal, and comments and other incoming emails
  are visible to the customer in the quotation's portal. The copies don't send
  emails or notifications.
* The To and Cc addresses of an incoming email are not copied, so that they are
  not suggested as recipients of the quotation.
* A quotation duplicated in a form opened from the opportunity also gets the
  messages. Duplicates made elsewhere don't.

Configuration
=============
\-

Usage
=====
* Open an opportunity and create a new quotation from it.

Known issues / Roadmap
======================
* Only the messages and attachments the user creating the quotation can read
  are copied.
* Orders created in code, or linked to the opportunity after creation, don't
  get the messages.
* The text a visitor writes in the website's contact form is saved in the
  opportunity's notes, not in its chatter, so it is not copied.
* Images in a message's text are not copied: they are still shown from the
  opportunity's attachment.
* The copied attachments are loaded into memory at once. Opportunities with
  very large files make the quotation creation slower.
* The copied messages are shown above the quotation's own creation message.

Credits
=======

Contributors
------------

* Jarmo Kortetjärvi <jarmo.kortetjarvi@futural.fi>
* Valtteri Lattu <valtteri.lattu@futural.fi>

Maintainer
----------

.. image:: https://futural.fi/templates/tawastrap/images/logo.png
   :alt: Futural Oy
   :target: https://futural.fi/

This module is maintained by Futural Oy
