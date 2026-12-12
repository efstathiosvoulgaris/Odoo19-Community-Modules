# -*- coding: utf-8 -*-
from markupsafe import Markup, escape

from odoo.tools import is_html_empty

# Generic terms of use. {seller} is the company's details, written once on
# install; afterwards the text belongs to the shop owner (Settings > Invoicing).
TERMS = """
<h1>Όροι Χρήσης και Πώλησης</h1>
<p>Οι παρόντες όροι διέπουν τις αγορές από το ηλεκτρονικό κατάστημα
<strong>{name}</strong> και τη χρήση του ιστότοπου. Με την υποβολή παραγγελίας ο πελάτης
δηλώνει ότι τους έχει διαβάσει και τους αποδέχεται.</p>

<h2>1. Στοιχεία πωλητή</h2>
<p>{seller}</p>

<h2>2. Προϊόντα και τιμές</h2>
<p>Οι τιμές που εμφανίζονται στον ιστότοπο περιλαμβάνουν ΦΠΑ, εκτός αν αναφέρεται
διαφορετικά, και δεν περιλαμβάνουν τα έξοδα αποστολής, που εμφανίζονται πριν την
ολοκλήρωση της παραγγελίας. Η διαθεσιμότητα και οι τιμές μπορεί να αλλάξουν χωρίς
προειδοποίηση. Αν ένα προϊόν δεν είναι διαθέσιμο ή υπάρχει προφανές λάθος τιμής,
ο πωλητής επικοινωνεί με τον πελάτη και η παραγγελία ακυρώνεται ή τροποποιείται
με τη συγκατάθεσή του.</p>

<h2>3. Παραγγελία και σύναψη σύμβασης</h2>
<p>Η σύμβαση συνάπτεται όταν ο πωλητής επιβεβαιώσει την παραγγελία με μήνυμα
ηλεκτρονικού ταχυδρομείου. Ο πελάτης οφείλει να δίνει σωστά και πλήρη στοιχεία
επικοινωνίας και παράδοσης.</p>

<h2>4. Τρόποι πληρωμής</h2>
<p>Οι διαθέσιμοι τρόποι πληρωμής εμφανίζονται κατά την ολοκλήρωση της παραγγελίας.
Για πληρωμές με κάρτα τα στοιχεία της κάρτας δεν περνούν ούτε αποθηκεύονται
στον πωλητή, αλλά διαχειρίζονται απευθείας από τον πάροχο πληρωμών.</p>

<h2>5. Παράδοση</h2>
<p>Οι τρόποι, τα κόστη και οι χρόνοι παράδοσης περιγράφονται στη σελίδα
<a href="/apostoli-paradosi">Αποστολή και Παράδοση</a>.</p>

<h2>6. Δικαίωμα υπαναχώρησης και επιστροφές</h2>
<p>Ο καταναλωτής έχει δικαίωμα να υπαναχωρήσει από τη σύμβαση εξ αποστάσεως χωρίς
αιτιολόγηση εντός 14 ημερών από την παραλαβή των προϊόντων, σύμφωνα με την
κείμενη νομοθεσία για την προστασία του καταναλωτή. Οι λεπτομέρειες, οι
εξαιρέσεις και η διαδικασία περιγράφονται στη σελίδα
<a href="/epistrofes-akyrosi">Επιστροφές και Ακυρώσεις</a>.</p>

<h2>7. Εγγύηση και ελαττωματικά προϊόντα</h2>
<p>Ο πωλητής ευθύνεται για τη μη συμμόρφωση των προϊόντων με τη σύμβαση για
<strong>2 έτη</strong> από την παράδοση (για μεταχειρισμένα ή ανακατασκευασμένα προϊόντα
το διάστημα μπορεί, αν έχει συμφωνηθεί, να περιορίζεται σε 1 έτος), σύμφωνα με την
κείμενη νομοθεσία. Η νόμιμη αυτή ευθύνη δεν θίγεται από τυχόν εμπορική εγγύηση
του κατασκευαστή ή του πωλητή, η οποία ισχύει επιπλέον. Σε περίπτωση ελαττώματος ο
πελάτης επικοινωνεί με τον πωλητή και παραδίδει το προϊόν με την απόδειξη αγοράς.</p>

<h2>8. Πνευματική ιδιοκτησία</h2>
<p>Τα κείμενα, οι εικόνες και τα λογότυπα του ιστότοπου ανήκουν στον πωλητή ή στους
νόμιμους δικαιούχους τους και δεν επιτρέπεται η αναπαραγωγή τους χωρίς
προηγούμενη γραπτή άδεια. Οι φωτογραφίες των προϊόντων είναι ενδεικτικές.</p>

<h2>9. Περιορισμός ευθύνης</h2>
<p>Ο πωλητής καταβάλλει κάθε προσπάθεια ώστε οι πληροφορίες του ιστότοπου να είναι
ακριβείς, χωρίς όμως να εγγυάται την πληρότητά τους. Δεν ευθύνεται για διακοπές
λειτουργίας του ιστότοπου ή για γεγονότα ανωτέρας βίας, στον βαθμό που το
επιτρέπει ο νόμος.</p>

<h2>10. Προσωπικά δεδομένα</h2>
<p>Η επεξεργασία των προσωπικών δεδομένων περιγράφεται στην
<a href="/politiki-aporritou">Πολιτική Απορρήτου</a>.</p>

<h2>11. Επίλυση διαφορών και εφαρμοστέο δίκαιο</h2>
<p>Στη σύμβαση εφαρμόζεται το ελληνικό δίκαιο. Ο καταναλωτής μπορεί να απευθυνθεί
στον πωλητή για κάθε παράπονο και, αν η διαφορά δεν επιλυθεί, στους φορείς
εξωδικαστικής επίλυσης καταναλωτικών διαφορών (π.χ. Συνήγορος του Καταναλωτή).
Ο καταναλωτής διατηρεί το δικαίωμα προσφυγής στα αρμόδια δικαστήρια.</p>

<h2>12. Τροποποίηση όρων</h2>
<p>Ο πωλητής μπορεί να τροποποιεί τους παρόντες όρους. Για κάθε παραγγελία
ισχύουν οι όροι που ήταν σε ισχύ κατά την υποβολή της.</p>
"""


def _seller(company):
    parts = [escape(company.name)]
    address = ' '.join(filter(None, [company.street, company.zip, company.city]))
    if address:
        parts.append(escape(address))
    if company.vat:
        parts.append(Markup('ΑΦΜ: %s') % company.vat)
    if company.company_registry:
        parts.append(Markup('ΓΕΜΗ: %s') % company.company_registry)
    if company.phone:
        parts.append(Markup('Τηλέφωνο: %s') % company.phone)
    if company.email:
        parts.append(Markup('Email: %s') % company.email)
    return Markup('<br/>').join(parts)


def set_company_terms(env):
    """Turn on /terms with the generic text, for companies that have none yet."""
    env['ir.config_parameter'].sudo().set_param('account.use_invoice_terms', 'True')
    env['website'].search([]).write({'cookies_bar': True})
    for company in env['res.company'].search([]):
        # A new database carries Odoo's sample terms («...liability of Odoo S.A.»):
        # that is no one's text, replace it. Terms the owner wrote are kept.
        terms = company.invoice_terms_html
        if not is_html_empty(terms) and 'Odoo S.A.' not in terms:
            continue
        text = TERMS.format(name=escape(company.name), seller=_seller(company))
        company.write({'terms_type': 'html', 'invoice_terms_html': text})


COOKIE_POLICY = """<t name="Cookie Policy" t-name="website.cookie_policy">
<t t-call="website.layout">
<div id="wrap" class="oe_structure">
<section class="pt8 pb8"><div class="container">
<h1 class="pt16 h2-fs">Πολιτική Cookies</h1>
<p>Τα cookies είναι μικρά αρχεία κειμένου που αποθηκεύει ο browser σας όταν επισκέπτεστε τον ιστότοπο.
Χρησιμοποιούμε μόνο τα απαραίτητα για τη λειτουργία του καταστήματος:</p>
<ul>
<li><strong>Συνεδρία (session)</strong>: σας κρατά συνδεδεμένους και θυμάται το καλάθι σας.</li>
<li><strong>Γλώσσα</strong>: θυμάται τη γλώσσα που διαλέξατε.</li>
<li><strong>Επιλογή cookies</strong>: θυμάται τι επιλέξατε στο μήνυμα για τα cookies.</li>
</ul>
<p>Δεν χρησιμοποιούμε cookies διαφήμισης ή παρακολούθησης. Αν στο μέλλον χρησιμοποιηθούν cookies
στατιστικών ή διαφήμισης, θα ζητηθεί πρώτα η συγκατάθεσή σας.</p>
<p>Μπορείτε να διαγράψετε ή να αποκλείσετε τα cookies από τις ρυθμίσεις του browser σας. Χωρίς τα
απαραίτητα cookies το καλάθι και η σύνδεση δεν λειτουργούν. Περισσότερα για τα δεδομένα σας στην
<a href="/politiki-aporritou">Πολιτική Απορρήτου</a>.</p>
</div></section>
</div>
</t>
</t>"""


def set_cookie_policy(env):
    """Core creates /cookie-policy as a long English page; replace its text with ours."""
    pages = env['website.page'].with_context(active_test=False).search([('url', '=', '/cookie-policy')])
    pages.view_id.write({'arch': COOKIE_POLICY})
    pages.write({'name': 'Πολιτική Cookies'})


# English phrase of the core sale emails -> Greek. Longer phrases first, so a short
# phrase never cuts a longer one.
MAIL_GREEK = {
    'is pending. It will be confirmed when the payment is received.':
        'είναι σε αναμονή. Θα επιβεβαιωθεί μόλις εισπραχθεί η πληρωμή.',
    'Here are some additional documents that may interest you:':
        'Ακολουθούν επιπλέον έγγραφα που μπορεί να σας ενδιαφέρουν:',
    'Here is an additional document that may interest you:':
        'Ακολουθεί ένα επιπλέον έγγραφο που μπορεί να σας ενδιαφέρει:',
    'Your order will be confirmed once the payment is confirmed.':
        'Η παραγγελία σας θα επιβεβαιωθεί μόλις επιβεβαιωθεί η πληρωμή.',
    'Do not hesitate to contact us if you have any questions.':
        'Για οποιαδήποτε απορία επικοινωνήστε μαζί μας.',
    'Thank you for your trust!': 'Σας ευχαριστούμε για την εμπιστοσύνη σας!',
    'Your payment reference is': 'Ο κωδικός πληρωμής σας είναι',
    'will remain to be paid.': 'θα παραμείνει ανεξόφλητο.',
    'remains to be paid.': 'παραμένει ανεξόφλητο.',
    'Shipping Description:': 'Περιγραφή αποστολής:',
    'A payment with reference': 'Η πληρωμή με κωδικό',
    'Shipping Method:': 'Τρόπος αποστολής:',
    'Payment Method:': 'Τρόπος πληρωμής:',
    'Untaxed Amount:': 'Καθαρή αξία:',
    'has been confirmed.': 'έχει επιβεβαιωθεί.',
    'for your order': 'για την παραγγελία σας',
    'amounting in': 'συνολικού ποσού',
    'Once confirmed,': 'Μόλις επιβεβαιωθεί,',
    'Pending Order': 'Παραγγελία σε αναμονή',
    'Your order': 'Η παραγγελία σας',
    'is pending.': 'είναι σε αναμονή.',
    'Bill to:': 'Τιμολόγηση σε:',
    'Ship to:': 'Αποστολή σε:',
    'Subtotal:': 'Μερικό σύνολο:',
    'Delivery:': 'Αποστολή:',
    'Quantity': 'Ποσότητα',
    'Products': 'Προϊόντα',
    'Tax Excl.': 'Χωρίς ΦΠΑ',
    'Tax Incl.': 'Με ΦΠΑ',
    'amounting': 'ποσού',
    '(Free)': '(Δωρεάν)',
    'Taxes:': 'ΦΠΑ:',
    'Total:': 'Σύνολο:',
    'Hello,': 'Γεια σας,',
    "or 'Order'": "or 'Παραγγελία'",
    '(Ref ': '(Αρ. ',
}

# The customer gets the terms and the withdrawal information in both order emails
# (a bank-transfer order only receives the payment-pending one).
MAIL_TERMS = (
    '<br/>Όροι Χρήσης και Πώλησης: <a t-att-href="object.get_base_url() + \'/terms\'">εδώ</a>. '
    'Δικαίωμα υπαναχώρησης και έντυπο υπαναχώρησης: '
    '<a t-att-href="object.get_base_url() + \'/epistrofes-akyrosi\'">εδώ</a>.<br/><br/>'
)


def set_sale_emails_greek(env):
    """Order confirmation and payment emails in Greek; the confirmation links the terms."""
    for xmlid in ('sale.mail_template_sale_confirmation', 'sale.mail_template_sale_payment_executed'):
        template = env.ref(xmlid)
        english = template.with_context(lang='en_US')
        values = {}
        for field in ('subject', 'body_html'):
            text = english[field]
            for phrase in sorted(MAIL_GREEK, key=len, reverse=True):
                text = text.replace(phrase, MAIL_GREEK[phrase])
            values[field] = text
        greek_help = MAIL_GREEK['Do not hesitate to contact us if you have any questions.']
        assert greek_help in values['body_html']
        values['body_html'] = values['body_html'].replace(greek_help, MAIL_TERMS + greek_help, 1)
        template.with_context(lang='el_GR').write(values)
