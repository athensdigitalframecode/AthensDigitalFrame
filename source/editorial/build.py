#!/usr/bin/env python3
"""Builds index.html, prices.html, en/index.html, en/prices.html from this folder.
Run from anywhere:  python3 source/editorial/build.py
Content is bilingual in-place: t(el, en). FAQ and process copy are read from ../legacy so the
original wording is preserved."""
import re, html, json, hashlib, glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
LEG = os.path.join(HERE, '..', 'legacy')
SITE = 'https://athensdigitalframe.vercel.app'
MAIL = 'athens.digitalframe@gmail.com'
IG = 'https://www.instagram.com/athens.digitalframe/'; DM = 'https://ig.me/m/athens.digitalframe'

def esc(s): return html.escape(s, quote=True)

# ---------- assets (content-hashed so they can be cached forever) ----------
def asset(name):
    src = os.path.join(HERE, name); data = open(src, 'rb').read()
    h = hashlib.sha1(data).hexdigest()[:8]; base, ext = os.path.splitext(name)
    out = f'{base}.{h}{ext}'
    for old in glob.glob(os.path.join(ROOT, 'assets', f'{base}.*{ext}')):
        if os.path.basename(old) != out: os.remove(old)
    open(os.path.join(ROOT, 'assets', out), 'wb').write(data)
    return '/assets/' + out
CSS = asset('site.css'); JS = asset('site.js'); FLAG = asset('flag.js')
CUBE = asset('cube-gl.js'), asset('cube.js'), asset('warp-text.js')   # home page only; cube.js falls back to the CSS cube without WebGL

# ---------- original FAQ / process copy ----------
def pairs(f):
    s = open(os.path.join(LEG, f), encoding='utf8').read()
    return [(html.unescape(a).strip(), html.unescape(b).strip()) for a, b in re.findall(r'data-el="([^"]*)"[^>]*?data-en="([^"]*)"', s)]
QA = pairs('faq.html')[2:-1]                      # 16 (question, answer) pairs as (el,en)
QA = [(QA[i], QA[i + 1]) for i in range(0, len(QA), 2)]
HW = pairs('how.html')
# the copy is cut out of the old HTML by position: stop the build if that HTML changed shape
assert len(QA) == 16, len(QA)
assert [x[1] for x in HW[7:22:3]] == [x[1] for x in HW[24:39:3]] == ['Day 1', 'Day 1–2', 'Day 2–4', 'Day 4', 'Day 5'], (HW[7:22:3], HW[24:39:3])
SITE_STEPS = [HW[7 + i * 3:10 + i * 3] for i in range(5)]
SHOP_STEPS = [HW[24 + i * 3:27 + i * 3] for i in range(5)]

LOGO = '<img class="mark" src="/assets/df-mark.png" width="145" height="121" alt="" decoding="async">'
ARROW = '<span class="ar" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M2 8h11.5M9 3.5 13.5 8 9 12.5"/></svg></span>'
ARROW_X = '<span class="ar x" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M4 12 12 4M5.5 4H12v6.5"/></svg></span>'  # external link

# ---------- six services = the six cube faces (wording from the master brief, section 4.5) ----------
# (title el, title en, text el, text en, face drawing: frame parts only, no arcs except the Discover lens)
SERVICES = [
    ('Ανακάλυψη', 'Discover', 'Γνωρίζουμε την επιχείρησή σου, το κοινό και τους στόχους σου, για να εντοπίσουμε ευκαιρίες και να ορίσουμε τη σωστή ψηφιακή κατεύθυνση.', 'We get to know your business, audience, and goals to uncover opportunities and define the right digital direction.',
     '<path d="M10 26V10h16M74 10h16v16M90 74v16H74M26 90H10V74"/><path d="M35 50a15 15 0 1 0 30 0a15 15 0 1 0-30 0"/><path d="M50 28v12M50 60v12M28 50h12M60 50h12"/>'),
    ('Σχεδιασμός', 'Design', 'Δημιουργούμε ξεχωριστές οπτικές ταυτότητες και προσεγμένα περιβάλλοντα χρήσης, συνδυάζοντας δημιουργικότητα, ευχρηστία και προσοχή στη λεπτομέρεια.', 'We create distinctive visual identities and thoughtful user interfaces, combining creativity, usability, and attention to detail.',
     '<path d="M10 14h80v72H10zM10 14h49v72M59 44h31M59 44v42M71 44v18h19"/>'),
    ('Ανάπτυξη', 'Develop', 'Μετατρέπουμε τις ιδέες σε responsive ιστοσελίδες υψηλής απόδοσης, με σύγχρονες τεχνολογίες και προσεκτικά σχεδιασμένη λειτουργικότητα.', 'We turn ideas into responsive, high-performance websites built with modern technologies and carefully considered functionality.',
     '<path d="M10 18h46M22 34h58M22 50h34M34 66h46M22 82h28"/><path class="au" d="M10 34v48"/>'),
    ('E-commerce', 'E-commerce', 'Χτίζουμε e-shops στα μέτρα σου, που κάνουν την αγορά απλή, βελτιώνουν τη διαδρομή του πελάτη και στηρίζουν την ανάπτυξη της επιχείρησης.', 'We build tailored online shopping experiences that make purchasing simple, improve customer journeys, and support business growth.',
     '<path d="M12 12h34v34H12zM54 12h34v34H54zM12 54h34v34H12z"/><path class="fill" d="M54 54h34v34H54z"/>'),
    ('Προβολή', 'Visibility', 'Ενισχύουμε την online παρουσία σου με βάσεις SEO, βελτιστοποίηση για τις μηχανές αναζήτησης και στρατηγικές που βοηθούν την επιχείρησή σου να βρίσκεται.', 'We strengthen your online presence through SEO foundations, search optimisation, and strategies that help your business get discovered.',
     '<path d="M10 90h80M18 90V70M34 90V58M50 90V44M66 90V28M82 90V12"/><path class="au" d="M10 12h10M10 28h6M10 44h10M10 58h6M10 70h10"/>'),
    ('Υποστήριξη', 'Support', 'Παρέχουμε συνεχή συντήρηση, τεχνική βοήθεια, βελτιώσεις και καθοδήγηση, ώστε η ψηφιακή σου παρουσία να λειτουργεί ομαλά.', 'We provide ongoing maintenance, technical assistance, improvements, and guidance to keep your digital presence working smoothly.',
     '<path d="M62 14H14v72h72V38"/><path class="au" d="M36 50l12 12 38-44"/>'),
]

# ---------- case studies: both are self-initiated concepts for fictional companies; every fact below is checked against the demo's code ----------
# texts are (el, en). To add a real client project later: add an entry, set concept=False and the chip and disclosure change.
CASES = {
    'tefraon': dict(
        name='TEFRAON', live='/tefraon/', og='assets/tefraon-og.jpg', other='olivane',
        sector=('Εστίαση · Αθήνα', 'Restaurant · Athens'),
        alt=('Η concept ιστοσελίδα TEFRAON: το λογότυπο και οι λέξεις TEFRAON και Elemental Gastronomy πάνω από μελιτζάνα που ψήνεται σε ανοιχτή φωτιά', 'TEFRAON concept website: the logo with TEFRAON and Elemental Gastronomy over an aubergine roasting on an open fire'),
        lead=('Δίγλωσση ιστοσελίδα για ένα φανταστικό εστιατόριο ανοιχτής φωτιάς στην Αθήνα. Η κράτηση δουλεύει ως επίδειξη· τίποτα δεν κρατείται ούτε αποστέλλεται.', 'A bilingual website for a fictional open-fire restaurant in Athens. The reservation works as a demo; nothing is booked or sent.'),
        brief=[('Το TEFRAON είναι ένα εστιατόριο που επινοήσαμε: σύγχρονη ελληνική κουζίνα πάνω σε ανοιχτή φωτιά, στην Αθήνα. Το όνομα βγαίνει από την τέφρα. Δεν υπάρχει πελάτης· το brief το θέσαμε μόνοι μας.', 'TEFRAON is a restaurant we made up: contemporary Greek cooking over open fire, in Athens. The name comes from τέφρα, the Greek word for ash. There is no client; we set the brief ourselves.'),
               ('Οι ιστοσελίδες εστιατορίων είναι συνήθως ή όμορφες και άβολες ή πρακτικές και αδιάφορες. Θέλαμε και τα δύο: κινηματογραφική αφήγηση που δεν κρύβει ποτέ το μενού, την κράτηση και τις πρακτικές πληροφορίες, σε κινητό και σε δύο γλώσσες.', 'Restaurant websites tend to be either beautiful and awkward, or practical and forgettable. We wanted both at once: cinematic storytelling that never hides the menu, the booking or the practical details, on phones and in two languages.')],
        direction=[('Βασάλτης, καμένη δρυς, λινό και το φως της χόβολης δίνουν την παλέτα. Οι φωτογραφίες και το βίντεο είναι δημιουργημένα με AI και απλώνονται σε μεγάλη κλίμακα.', 'Basalt, blackened oak, linen and ember light set the palette. The photographs and the video are AI-generated and run at a dramatic scale.'),
                   ('Η GFS Didot κρατά τους τίτλους με την ίδια φροντίδα σε ελληνικά και λατινικά και η Noto Sans τα κείμενα. Το σήμα είναι ένα λεπτό Τ δίπλα σε έναν μισό δίσκο.', 'GFS Didot carries the headlines with equal care in Greek and Latin, and Noto Sans the text. The mark is a thin T beside a half-disc.')],
        palette=['#141310', '#eae3d8', '#b7a58c', '#ac482a'],
        fonts=[('GFS Didot', ('τίτλοι', 'headlines')), ('Noto Sans', ('κείμενα και interface', 'text and interface')), ('Noto Serif Display', ('πλάγια', 'italics'))],
        stages=[('/assets/tefraon-s1', False, ('Το κεφάλαιο «Ignition»: το έτοιμο πιάτο αρνιού, τέταρτο βήμα', 'The Ignition chapter: the finished lamb dish, step four')),
                ('/assets/tefraon-s2', False, ('Το φθινοπωρινό μενού με ένα πιάτο ανοιχτό στον συνδυασμό κρασιού', 'The autumn menu with one course opened to its wine pairing')),
                ('/assets/tefraon-s3', False, ('Κράτηση, τρίτο βήμα: τραπέζι σε διαδραστική κάτοψη', 'Reservation, step three: a table on an interactive floor plan'))],
        parts=[(('Αφήγηση σε κεφάλαια', 'Story in chapters'), ('Από τις πρώτες ύλες στη φωτιά και στο πιάτο. Στον υπολογιστή το κεφάλαιο «Ignition» μένει σταθερό όσο κυλάς.', 'From raw ingredients through fire to the plate. On desktop the Ignition chapter holds still while you scroll.')),
               (('Εποχικά μενού και κρασιά', 'Seasonal menus and wine'), ('Ένα μενού γευσιγνωσίας για κάθε εποχή, με συνδυασμούς από ελληνικές ποικιλίες.', 'A tasting menu for each season, with pairings by Greek grape variety.')),
               (('Κράτηση σε πέντε βήματα', 'Five-step reservation'), ('Ημερομηνία, μενού, τραπέζι σε κάτοψη, στοιχεία και επιβεβαίωση. Δοκιμαστική: δεν κρατά και δεν στέλνει τίποτα.', 'Date, menu, a table on a floor plan, details and confirmation. Demo only: nothing is booked or sent.')),
               (('Δύο γλώσσες', 'Two languages'), ('Κάθε σελίδα, μενού και μήνυμα υπάρχει σε ελληνικά και αγγλικά.', 'Every page, menu and message exists in Greek and English.'))],
        responsive=('Στο κινητό η εισαγωγή παραλείπεται για να φορτώνει πιο γρήγορα, το βίντεο έρχεται σε κάθετη εκδοχή και η κάτοψη γίνεται λίστα τραπεζιών.', 'On phones the intro is skipped so the page loads faster, the video comes in a vertical cut and the floor plan becomes a list of tables.'),
        motion=('Βίντεο στην αρχή, κεφάλαια με κύλιση και ένα προαιρετικό εφέ WebGL στο πιάτο, όλα με κουμπί παύσης. Αν έχεις ζητήσει μειωμένη κίνηση στη συσκευή σου, η σελίδα μένει στατική.', 'A hero video, scroll-driven chapters and an optional WebGL effect on the dish, each with a pause control. If you have asked your device for reduced motion, the page stays static.'),
        sample=('Το εστιατόριο, ο σεφ, τα μενού, οι τιμές και η διαθεσιμότητα είναι επινοημένα. Οι φωτογραφίες και το βίντεο είναι δημιουργημένα με AI. Η κράτηση και η φόρμα ιδιωτικής εκδήλωσης δεν στέλνουν τίποτα.', 'The restaurant, chef, menus, prices and availability are invented. The photographs and the video are AI-generated. The reservation and the private-dining form send nothing.')),
    'olivane': dict(
        name='Olivane Estate', live='/olivane/', og='olivane/og.jpg', other='enuma',
        sector=('Real estate · Κύπρος', 'Real estate · Cyprus'),
        alt=('Η concept ιστοσελίδα Olivane Estate: μια βίλα πάνω από τη θάλασσα στο ηλιοβασίλεμα', 'Olivane Estate concept website: a villa above the sea at sunset'),
        lead=('Ιστοσελίδα για μια φανταστική κατασκευαστική εταιρεία: το σπίτι χτίζεται μπροστά στα μάτια σου καθώς κυλάς τη σελίδα.', 'A website for a fictional property developer: the home builds itself in front of you as you scroll.'),
        brief=[('Η Olivane Estate είναι μια εταιρεία που επινοήσαμε: κατασκευάζει κατοικίες στη Λεμεσό της Κύπρου. Δεν υπάρχει πελάτης· το brief το θέσαμε μόνοι μας.', 'Olivane Estate is a company we made up: a developer building homes in Limassol, Cyprus. There is no client; we set the brief ourselves.'),
               ('Το ερώτημα ήταν πώς δείχνεις ένα σπίτι που ακόμα χτίζεται. Η απάντηση έγινε η ίδια η σελίδα: καθώς κυλάς, το σπίτι περνά από το σχέδιο στον σκελετό και στο έτοιμο σπίτι το σούρουπο.', 'The question was how to show a home that is still being built. The answer became the page itself: as you scroll, the house goes from blueprint to structure to the finished home at dusk.')],
        direction=[('Σκοτεινό, κινηματογραφικό και ήσυχο. Ένα νυχτερινό μπλε φόντο αφήνει τη ζεστή βραδινή φωτογραφία να κρατά τη σελίδα.', 'Dark, cinematic and quiet. A night-blue background lets the warm evening photography carry the page.'),
                   ('Οι τίτλοι είναι σε serif με έντονη αντίθεση και τα κείμενα σε στενό sans. Τα χρώματα έμφασης είναι ροδακινί, κοραλί και τιρκουάζ.', 'Headlines are set in a high-contrast serif and text in a tight sans. The accent colours are peach, coral and teal.')],
        palette=['#070a12', '#ffbd80', '#ff6f61', '#5ee6d0'],
        fonts=[('Instrument Serif', ('τίτλοι', 'headlines')), ('Inter Tight', ('κείμενα και interface', 'text and interface'))],
        stages=[('/olivane/img/blueprint-m', True, ('Το σχέδιο του σπιτιού', 'The blueprint of the house')), ('/olivane/img/bare-m', True, ('Ο σκελετός του σπιτιού', 'The structure of the house')), ('/olivane/img/dusk-m', True, ('Το έτοιμο σπίτι το σούρουπο', 'The finished home at dusk'))],
        parts=[(('Ιστορία κατασκευής με κύλιση', 'Scroll-to-build story'), ('Τρία στάδια σε μία κύλιση: σχέδιο, σκελετός, έτοιμο σπίτι.', 'Three stages in one scroll: blueprint, structure, finished home.')),
               (('Κάρτες ακινήτων', 'Property listings'), ('Έξι ακίνητα-δείγματα σε κάρτες, με φίλτρα τύπου, περιοχής, υπνοδωματίων και τιμής.', 'Six sample properties as cards, with filters for type, area, bedrooms and price.')),
               (('Φόρμες επίσκεψης και φυλλαδίου', 'Site-visit and brochure forms'), ('Δοκιμαστικές φόρμες: δείχνουν τη ροή, δεν στέλνουν τίποτα.', 'Demo forms: they show the flow and send nothing.'))],
        responsive=('Οι εικόνες σερβίρονται σε AVIF με εναλλακτικό WebP και σε ξεχωριστά μεγέθη για κινητό.', 'Images are served as AVIF with a WebP fallback, in separate sizes for phones.'),
        motion=('Η ιστορία κατασκευής οδηγείται από τη θέση της κύλισης. Αν έχεις ζητήσει μειωμένη κίνηση στη συσκευή σου, η σελίδα το σέβεται.', 'The build story is driven by scroll position. If you have asked your device for reduced motion, the page respects it.'),
        sample=('Η εταιρεία, η ιστορία της, τα νούμερα και τα ακίνητα είναι επινοημένα. Οι φόρμες δεν στέλνουν τίποτα.', 'The company, its history, its figures and its listings are invented. The forms send nothing.')),
    'enuma': dict(
        name='ENUMA ELISH', live='/enuma/', og='enuma/og.jpg', other='last-train',
        sector=('E-shop · Streetwear', 'E-shop · Streetwear'),
        alt=('Το concept e-shop ENUMA ELISH: ο τεράστιος τίτλος ENUMA ELISH πάνω σε κόκκινη, ασπρόμαυρη φωτογραφία δρόμου', 'ENUMA ELISH concept e-shop: the oversized ENUMA ELISH title over a red-tinted black-and-white street photo'),
        lead=('E-shop για ένα φανταστικό streetwear brand ανάμεσα στο Τόκιο και την Αθήνα. Το καλάθι δουλεύει· το checkout και τα προϊόντα είναι δείγματα.', 'An e-shop for a fictional streetwear label between Tokyo and Athens. The bag works; the checkout and the products are samples.'),
        brief=[('Το ENUMA ELISH είναι ένα brand που επινοήσαμε: ρούχα κομμένα oversized, εμπνευσμένα από τα στενά του Τόκιο και τους τοίχους των Εξαρχείων. Δεν υπάρχει πελάτης.', 'ENUMA ELISH is a brand we made up: oversized clothes inspired by Tokyo backstreets and the walls of Exarchia. There is no client.'),
               ('Το brief: ένα e-shop που έχει ταυτότητα σαν lookbook αλλά πουλάει σαν κατάστημα. Σωστή επιλογή μεγέθους, καθαρό καλάθι, ξεκάθαρα μεταφορικά και επιστροφές.', 'The brief: an e-shop with the identity of a lookbook that still sells like a store. Reliable size selection, a clear bag, upfront shipping and returns.')],
        direction=[('Ξεβαμμένο μαύρο, γκρι μπετόν και βρώμικο λευκό, με ένα βαθύ κόκκινο μόνο ως γέμισμα. Ασπρόμαυρες φωτογραφίες με κόκκο φιλμ.', 'Washed black, concrete grey and dirty white, with one deep red used only as a fill. Black-and-white photos with film grain.'),
                   ('Τεράστιοι condensed τίτλοι, monospace για τα κείμενα και ιαπωνικά και ελληνικά ως τρίτη φωνή. Τετράγωνες γωνίες παντού, χωρίς διαβαθμίσεις.', 'Huge condensed headlines, monospace text, and Japanese and Greek as a third voice. Square corners everywhere, no gradients.')],
        palette=['#111111', '#858585', '#eae7e0', '#a51f25'],
        fonts=[('Big Shoulders Display', ('τίτλοι', 'headlines')), ('IBM Plex Mono', ('κείμενα και interface', 'text and interface')), ('Noto Sans JP', ('ιαπωνικά', 'Japanese'))],
        stages=[('/assets/enuma-s1', False, ('Η αρχική με το νέο drop και τα φίλτρα', 'The home page with the new drop and its filters')), ('/assets/enuma-s2', False, ('Η σελίδα προϊόντος με χρώματα, μεγέθη και οδηγό μεγεθών', 'The product page with colours, sizes and the size guide')), ('/assets/enuma-s3', False, ('Το καλάθι με τη μπάρα για δωρεάν μεταφορικά', 'The bag with the free-shipping meter'))],
        parts=[(('Αρχική σαν lookbook', 'Lookbook home page'), ('Hero, ιστορία δύο πόλεων, campaign και ασύμμετρο πλέγμα προϊόντων με φίλτρα.', 'Hero, a two-city brand story, a campaign and an asymmetric product grid with filters.')),
               (('Κατάλογος και αναζήτηση', 'Catalogue and search'), ('Συλλογές με φίλτρα και ταξινόμηση, και άμεση αναζήτηση προϊόντων.', 'Collections with filters and sorting, plus instant product search.')),
               (('Σελίδα προϊόντος', 'Product page'), ('Χρώμα και μέγεθος με διαθεσιμότητα, οδηγός μεγεθών ανά είδος, ύψος μοντέλου και sticky κουμπί στο κινητό.', 'Colour and size with live stock, a size guide per garment type, the model\'s height and a sticky add-to-bag on phones.')),
               (('Καλάθι', 'Bag'), ('Συρόμενο καλάθι με ποσότητες και μπάρα για δωρεάν μεταφορικά. Το checkout είναι δοκιμαστικό.', 'A slide-in bag with quantities and a free-shipping meter. The checkout is a demo.')),
               (('Βοήθεια και επικοινωνία', 'Help and contact'), ('Μεταφορικά, επιστροφές 14 ημερών, συχνές ερωτήσεις και φόρμα επικοινωνίας (δοκιμαστική).', 'Shipping, 14-day returns, FAQ and a contact form (demo only).'))],
        responsive=('Στο κινητό οι φωτογραφίες προϊόντος γίνονται συρόμενες και το κουμπί αγοράς μένει κολλημένο στο κάτω μέρος.', 'On phones the product photos become swipeable and the add-to-bag button stays fixed at the bottom.'),
        motion=('Κυλιόμενα κείμενα με κουμπί παύσης και ένα reveal στον τίτλο. Αν έχεις ζητήσει μειωμένη κίνηση στη συσκευή σου, όλα σταματούν.', 'Scrolling tickers with a pause button and one reveal on the title. If you have asked your device for reduced motion, it all stops.'),
        sample=('Το brand, τα προϊόντα, οι τιμές, το απόθεμα και οι πολιτικές είναι δείγματα. Το καλάθι μένει μόνο στον browser σου· το checkout και οι φόρμες δεν στέλνουν τίποτα.', 'The brand, products, prices, stock and policies are samples. The bag stays only in your browser; the checkout and forms send nothing.')),
    'last-train': dict(
        name='ENUMA ELISH · Last Train', live='/last-train/', og='last-train/og.jpg', other='arclines',
        sector=('E-shop · Streetwear drop', 'E-shop · Streetwear drop'),
        alt=('Το concept e-shop ENUMA ELISH Last Train: οι λέξεις ENUMA και ELISH δεξιά κι αριστερά από φωτογραφία αποβάθρας του μετρό της Αθήνας', 'ENUMA ELISH Last Train concept e-shop: the words ENUMA and ELISH either side of a photo of an Athens metro platform'),
        lead=('Ένα drop για το ίδιο φανταστικό brand: η αποβάθρα του μετρό της Αθήνας συναντά το τελευταίο τρένο του Τόκιο. Το τρένο μπαίνει στον σταθμό καθώς κυλάς. Το καλάθι δουλεύει· τα προϊόντα και οι τιμές είναι δείγματα.', "A drop for the same fictional label: an Athens metro platform meets Tokyo's last train. The train pulls into the station as you scroll. The bag works; the products and prices are samples."),
        brief=[('Το brief: ένα fashion e-shop που μοιάζει με brand με δική του art direction και όχι με template, εμπνευσμένο από το μετρό της Αθήνας και την street κουλτούρα του Τόκιο. Δεν υπάρχει πελάτης.', 'The brief: a fashion e-shop that feels like an art-directed label rather than a template, drawn from the Athens metro and Tokyo street culture. There is no client.'),
               ('Χτίστηκε ως θέμα Shopify με οκτώ δείγματα προϊόντων. Εδώ βλέπεις μια στατική εκδοχή της αρχικής του σελίδας: το καλάθι μένει στον browser σου και δεν υπάρχει checkout.', 'It was built as a Shopify theme with eight sample products. This is a static version of its home page: the bag stays in your browser and there is no checkout.')],
        direction=[('Μαύρο του τούνελ, γκρι πλακάκι, πράσινο σίδερο και κίτρινο νατρίου: τα χρώματα της αποβάθρας. Φωτογραφίες από σταθμό και κείμενα σε ελληνικά, αγγλικά και ιαπωνικά.', 'Tunnel black, tile grey, iron green and sodium yellow: the colours of the platform. Station photographs, and copy in Greek, English and Japanese.'),
                   ('Η πλοήγηση μιλάει σαν μετρό: η «επόμενη στάση» αλλάζει σε κάθε ενότητα, ένας πίνακας αναχωρήσεων μετράει αντίστροφα και το footer είναι χάρτης γραμμής.', 'The navigation talks like a metro: the "next stop" changes with each section, a departure board counts down and the footer is a line map.')],
        palette=['#0d0e0c', '#ece9e1', '#f2b705', '#24342a'],
        fonts=[('Commissioner', ('τίτλοι και κείμενα', 'headlines and text')), ('JetBrains Mono', ('πινακίδες και ετικέτες', 'signs and labels'))],
        stages=[('/assets/last-train-s1', False, ('Το τρένο μπαίνει στον σταθμό καθώς κυλάς', 'The train pulls into the station as you scroll')),
                ('/assets/last-train-s2', False, ('Η κρεμάστρα: κάθε κομμάτι γυρίζει όταν περνάς από πάνω', 'The rail: each piece turns when you hover over it')),
                ('/assets/last-train-s3', False, ('Ένα κομμάτι ανοίγει πάνω από την αποβάθρα, με μεγέθη και καλάθι', 'A piece opens over the platform, with sizes and the bag'))],
        parts=[(('Hero με τρένο', 'Train hero'), ('Το τρένο φτάνει καρέ-καρέ καθώς κυλάς, ενώ ένας πίνακας αναχωρήσεων μετράει αντίστροφα.', 'The train arrives frame by frame as you scroll, while a departure board counts down.')),
               (('Η κρεμάστρα', 'The rail'), ('Οκτώ κομμάτια σε μια ράγα που κυλάει οριζόντια· το καθένα γυρίζει όταν περνάς από πάνω.', 'Eight pieces on a rail that moves sideways; each one turns when you hover over it.')),
               (('Καμπάνια', 'Campaign'), ('Φωτογραφίες της αποβάθρας με parallax και κείμενα σε τρεις γλώσσες.', 'Platform photographs with parallax and copy in three languages.')),
               (('Συλλογή και καλάθι', 'Collection and bag'), ('Πλέγμα με φίλτρα ανά κατηγορία, γρήγορη προσθήκη ανά μέγεθος και συρτάρι καλαθιού.', 'A grid with category filters, quick add by size and a slide-out bag.'))],
        responsive=('Στο κινητό το τρένο φορτώνει τα μισά καρέ και η κρεμάστρα γίνεται λωρίδα που σύρεις με το δάχτυλο.', 'On phones the train loads half the frames and the rail becomes a strip you swipe with your finger.'),
        motion=('Αν έχεις ζητήσει μειωμένη κίνηση στη συσκευή σου, το parallax σταματά και το τρένο ακολουθεί το scroll χωρίς εξομάλυνση.', 'If you have asked your device for reduced motion, the parallax stops and the train follows the scroll without easing.'),
        sample=('Το brand, τα προϊόντα, οι τιμές, τα υλικά και οι χρόνοι αποστολής είναι δείγματα. Το καλάθι μένει μόνο στον browser σου· το checkout και η φόρμα newsletter δεν στέλνουν τίποτα.', 'The brand, products, prices, fabrics and shipping times are samples. The bag stays only in your browser; the checkout and the newsletter form send nothing.')),
    # Next.js static export; rebuild from the TEFRAON repo with `pnpm export:adf ../AthensDigitalFrame` (replaces tefraon/).,
    'arclines': dict(
        name='Arclines Freight', live='/arclines/', og='arclines/og.jpg', other='tefraon',
        sector=('Logistics · Asia-Pacific', 'Logistics · Asia-Pacific'),
        alt=('Η concept ιστοσελίδα Arclines Freight: μια σκοτεινή υδρόγειος με διαδρομές φορτίων', 'Arclines Freight concept website: a dark globe with freight routes'),
        lead=('Εταιρική ιστοσελίδα για μια φανταστική εταιρεία logistics. Τα στατιστικά, οι μαρτυρίες και τα νέα είναι δείγματα και δεν αντιστοιχούν σε πραγματικούς πελάτες.', 'A corporate website for a fictional logistics company. The statistics, testimonials and news are samples and do not correspond to real customers.'),
        brief=[('Η Arclines Freight είναι ένα επινοημένο brand logistics στην περιοχή Ασίας-Ειρηνικού: αεροπορικές και θαλάσσιες μεταφορές, εκτελωνισμός, αποθήκευση και project cargo. Δεν υπάρχει πελάτης.', 'Arclines Freight is a made-up Asia-Pacific logistics brand: air and ocean freight, customs brokerage, warehousing and project cargo. There is no client.'),
               ('Θέσαμε στον εαυτό μας ένα εταιρικό brief: πολλή πληροφορία, διαφορετικά κοινά και ένα brand που πρέπει να δείχνει αξιόπιστο πριν δείξει έξυπνο.', 'We set ourselves a corporate brief: a lot of information, several audiences, and a brand that has to look dependable before it looks clever.')],
        direction=[('Σχεδόν μαύρο και ένα μόνο ηλεκτρικό μπλε, με παγωμένους και χάρτινους τόνους στις φωτεινές ενότητες.', 'Near-black and a single electric blue, with ice and paper tones for the light sections.'),
                   ('Τεχνική γραμματοσειρά για τους τίτλους, γεωμετρικό sans για την ανάγνωση. Η υδρόγειος με τις διαδρομές σχεδιάζεται με κώδικα πάνω σε canvas· δεν είναι βίντεο.', 'A technical display face for headlines, a geometric sans for reading. The globe with its routes is drawn in code on a canvas; it is not a video.')],
        palette=['#06070b', '#1a1de6', '#bfe3ff', '#e9edf6'],
        fonts=[('Tomorrow', ('τίτλοι', 'headlines')), ('Space Grotesk', ('κείμενα', 'text'))],
        stages=[('/assets/arclines-s1', False, ('Η αρχική οθόνη: η υδρόγειος με τις διαδρομές και ο τίτλος «Every leg of the journey»', 'The opening screen: the route globe and the headline "Every leg of the journey"')), ('/assets/arclines-s2', False, ('Σκηνή με κύλιση στις υπηρεσίες: το κοντέινερ φορτώνεται σε φορτηγό', 'Scroll scene in the services: a container is loaded onto a truck')), ('/assets/arclines-s3', False, ('Η δοκιμαστική φόρμα προσφοράς', 'The demo quote form'))],
        parts=[(('Πέντε υπηρεσίες', 'Five services'), ('Air Freight, Ocean Freight, Customs Brokerage, Warehousing and 3PL, Project Cargo.', 'Air Freight, Ocean Freight, Customs Brokerage, Warehousing and 3PL, Project Cargo.')),
               (('Σκηνές με κύλιση', 'Scroll-driven scenes'), ('Ένα πλοίο, ένα φορτηγό και ένα μηχάνημα στοιβασίας κινούνται καθώς κυλάς.', 'A ship, a truck and a container stacker move as you scroll.')),
               (('Στοιχεία εμπιστοσύνης, ως δείγματα', 'Proof points, as samples'), ('Στατιστικά, μαρτυρίες, νέα και συχνές ερωτήσεις: όλα δείγματα, για να φανεί η δομή.', 'Statistics, testimonials, news and FAQ: all samples, there to show the structure.')),
               (('Φόρμα προσφοράς', 'Quote form'), ('Δοκιμαστική: δείχνει τη ροή, δεν στέλνει τίποτα.', 'Demo only: it shows the flow and sends nothing.'))],
        responsive=('Στο κινητό η πλοήγηση γίνεται συρόμενο μενού και η διάταξη ελέγχθηκε σε κάθετο και οριζόντιο προσανατολισμό.', 'On phones the navigation becomes a drawer, and the layout was checked in portrait and landscape.'),
        motion=('Οι σκηνές οδηγούνται από τη θέση της κύλισης. Αν έχεις ζητήσει μειωμένη κίνηση στη συσκευή σου, η σελίδα το σέβεται.', 'The scenes are driven by scroll position. If you have asked your device for reduced motion, the page respects it.'),
        sample=('Η εταιρεία, τα στατιστικά, οι μαρτυρίες, τα ονόματα πελατών και τα νέα είναι δείγματα χωρίς αντίκρισμα.', 'The company, statistics, testimonials, client names and news are placeholders.')),
}

# Industries page: (industry, offer, six features), each as (el, en). English copy from the owner; no prices here yet.
INDUSTRIES = [
    (('Κομμωτήρια & κλινικές αισθητικής', 'Beauty Salons & Aesthetic Clinics'), ('Σύστημα κρατήσεων & διατήρησης πελατών', 'Salon Booking & Retention System'), [
        ('Online κρατήσεις ραντεβού και προκαταβολές', 'Online appointment scheduling and deposits'),
        ('Αυτόματες υπενθυμίσεις ραντεβού μέσω WhatsApp/SMS', 'Automated WhatsApp/SMS appointment reminders'),
        ('Υπενθυμίσεις για νέο ραντεβού μετά την επίσκεψη', 'Rebooking reminders after appointments'),
        ('Αυτόματη κάλυψη ακυρώσεων από λίστα αναμονής', 'Automated waitlist filling after cancellations'),
        ('Αιτήματα για κριτικές στο Google', 'Google review requests'),
        ('Καμπάνιες επανασύνδεσης με ανενεργούς πελάτες', 'Inactive customer re-engagement campaigns')]),
    (('Οδοντιατρεία & οδοντίατροι', 'Dental Clinics & Dentists'), ('Σύστημα ραντεβού & επανεξέτασης ασθενών', 'Patient Appointment & Recall System'), [
        ('Φόρμες για νέους ασθενείς και ειδοποιήσεις για επανάκληση', 'New patient inquiry forms and callback alerts'),
        ('Υπενθυμίσεις και αλλαγές ραντεβού', 'Appointment reminders and rescheduling'),
        ('Υπενθυμίσεις για τακτικό έλεγχο και καθαρισμό', 'Routine checkup and cleaning recall reminders'),
        ('Αυτόματη απάντηση σε αναπάντητες κλήσεις', 'Missed-call follow-up automation'),
        ('Βελτιστοποίηση προφίλ στο Google Maps', 'Google Maps profile optimization'),
        ('Αιτήματα για κριτικές ασθενών', 'Patient review requests')]),
    (('Δερματολόγοι & κλινικές αισθητικής ιατρικής', 'Dermatologists & Cosmetic Medicine Clinics'), ('Σύστημα μετατροπής αιτημάτων σε συνεδρίες', 'Consultation Conversion System'), [
        ('Landing pages για αιτήματα συνεδρίας', 'Consultation request landing pages'),
        ('Αυτόματες απαντήσεις σε νέα αιτήματα', 'Automated responses to new inquiries'),
        ('Online κράτηση συνεδρίας', 'Online consultation appointment scheduling'),
        ('Follow-up σε αιτήματα που έμειναν αναπάντητα', 'Follow-up on unanswered inquiries'),
        ('Ενημερωτικές συχνές ερωτήσεις και σελίδες θεραπειών', 'Educational FAQs and treatment/service pages'),
        ('Υπενθυμίσεις για επόμενες συνεδρίες', 'Follow-up reminders for future consultations')]),
    (('Studios pilates, yoga & γυμναστήρια', 'Pilates, Yoga & Fitness Studios'), ('Σύστημα ανάπτυξης συνδρομών', 'Membership Growth System'), [
        ('Landing pages για δωρεάν δοκιμαστικό μάθημα', 'Free-trial class landing pages'),
        ('Αυτόματο follow-up από τη δοκιμή στη συνδρομή', 'Trial-to-membership automated follow-ups'),
        ('Αυτόματες υπενθυμίσεις κρατήσεων μαθημάτων', 'Automated class booking reminders'),
        ('Λίστες αναμονής για γεμάτα μαθήματα', 'Waitlists for fully booked classes'),
        ('Καμπάνιες επανασύνδεσης με ανενεργά μέλη', 'Inactive-member re-engagement campaigns'),
        ('Υπενθυμίσεις ανανέωσης συνδρομής', 'Membership renewal reminders')]),
    (('Εταιρείες ανακαινίσεων & κατασκευών', 'Home Renovation & Construction Companies'), ('Σύστημα αυτοματισμού από το αίτημα στην προσφορά', 'Lead-to-Quote Automation System'), [
        ('Φόρμες αιτήματος προσφοράς', 'Quote request forms'),
        ('Αυτόματες απαντήσεις σε νέα αιτήματα', 'Automated responses to new leads'),
        ('Προγραμματισμός συναντήσεων και αυτοψιών', 'Consultation and site-visit scheduling'),
        ('Follow-up σε προσφορές που δεν έχουν εγκριθεί', 'Follow-ups on unaccepted quotations'),
        ('Galleries έργων πριν και μετά', 'Before-and-after project galleries'),
        ('Παρακολούθηση πορείας υποψήφιων πελατών', 'Lead pipeline tracking')]),
    (('Διακοσμητές & αρχιτέκτονες', 'Interior Designers & Architects'), ('Σύστημα αιτημάτων έργου & follow-up', 'Project Inquiry & Follow-Up System'), [
        ('Premium ιστοσελίδες portfolio', 'High-end portfolio websites'),
        ('Φόρμες αιτήματος έργου με αξιολόγηση προϋπολογισμού', 'Project inquiry forms with budget qualification'),
        ('Αυτόματος προγραμματισμός συναντήσεων', 'Automated consultation scheduling'),
        ('Follow-up σε προτάσεις', 'Follow-ups on proposals'),
        ('Αυτοματοποιημένη υποδοχή νέων πελατών', 'Client onboarding automation'),
        ('Ενημερώσεις πορείας έργου και επικοινωνία', 'Project status updates and communication')]),
    (('Boutique ξενοδοχεία & πολυτελή διαμερίσματα', 'Boutique Hotels & Luxury Apartments'), ('Σύστημα απευθείας κρατήσεων & εμπειρίας επισκέπτη', 'Direct Booking & Guest Experience System'), [
        ('Ιστοσελίδες που φέρνουν κρατήσεις, με απευθείας κράτηση', 'High-converting websites with direct booking integration'),
        ('Αυτόματες απαντήσεις σε αιτήματα κράτησης', 'Automated responses to booking inquiries'),
        ('Μηνύματα WhatsApp/email πριν την άφιξη με οδηγίες check-in', 'Pre-arrival WhatsApp/email messages with check-in information'),
        ('Αυτόματες προτάσεις για επιπλέον υπηρεσίες και εμπειρίες', 'Automated upselling of additional services and experiences'),
        ('Αιτήματα για κριτικές στο Google μετά το check-out', 'Post-checkout Google review requests'),
        ('Καμπάνιες και προσφορές για επαναλαμβανόμενους επισκέπτες', 'Repeat-guest campaigns and special offers')]),
    (('Καταστήματα επίπλων & διακόσμησης', 'Furniture & Home Decor Stores'), ('Σύστημα αιτημάτων προϊόντων & πωλήσεων', 'Product Inquiry & Sales Conversion System'), [
        ('Premium ιστοσελίδες καταλόγου και e-shops', 'Premium product catalog websites and e-commerce stores'),
        ('Φόρμες ερωτήσεων για προϊόντα και αυτόματες απαντήσεις', 'Product inquiry forms and automated responses'),
        ('Follow-up σε εγκαταλελειμμένα καλάθια και ημιτελείς αγορές', 'Abandoned cart and incomplete purchase follow-ups'),
        ('Αυτόματες ειδοποιήσεις για παράδοση και κατάσταση παραγγελίας', 'Automated delivery and order status notifications'),
        ('Καμπάνιες με εξατομικευμένες προτάσεις προϊόντων', 'Personalized product recommendation campaigns'),
        ('Καμπάνιες για κριτικές και επαναλαμβανόμενες αγορές', 'Customer review and repeat-purchase campaigns')]),
    (('Κοσμηματοπωλεία & boutiques μόδας', 'Jewelry & Fashion Boutiques'), ('Σύστημα πωλήσεων & διατήρησης πελατών για boutiques', 'Boutique Sales & Customer Retention System'), [
        ('Premium e-shops και ψηφιακοί κατάλογοι', 'Premium e-commerce websites and digital catalogs'),
        ('Κρατήσεις για ιδιωτικά ραντεβού αγορών', 'Private shopping appointment scheduling'),
        ('Αυτόματες απαντήσεις για διαθεσιμότητα προϊόντων', 'Automated responses to product availability inquiries'),
        ('Μηνύματα ανάκτησης εγκαταλελειμμένων καλαθιών', 'Abandoned cart recovery messages'),
        ('Καμπάνιες VIP πελατών και ανακοινώσεις νέων συλλογών', 'VIP customer campaigns and new collection announcements'),
        ('Εξατομικευμένο follow-up και καμπάνιες επιβράβευσης', 'Personalized customer follow-ups and loyalty campaigns')]),
    (('Κέντρα φυσικοθεραπείας', 'Physiotherapy Clinics'), ('Σύστημα κρατήσεων & διατήρησης ασθενών', 'Patient Booking & Retention System'), [
        ('Online κράτηση ραντεβού και αξιολόγησης', 'Online appointment and assessment scheduling'),
        ('Αυτόματες υπενθυμίσεις ραντεβού', 'Automated appointment reminders'),
        ('Υπενθυμίσεις για τις προτεινόμενες συνεδρίες θεραπείας', 'Follow-up reminders for recommended treatment sessions'),
        ('Follow-up σε χαμένα ραντεβού και ακυρώσεις', 'Missed appointment and cancellation follow-ups'),
        ('Καμπάνιες για νέα ραντεβού και επανασύνδεση ασθενών', 'Patient rebooking and re-engagement campaigns'),
        ('Αιτήματα για κριτικές στο Google και τοπικό SEO', 'Google review requests and local search optimization')]),
    (('Μεσιτικά γραφεία', 'Real Estate Agencies'), ('Σύστημα αυτοματισμού αιτημάτων & επισκέψεων ακινήτων', 'Property Lead & Viewing Automation System'), [
        ('Ιστοσελίδες αγγελιών ακινήτων και landing pages', 'Property listing websites and landing pages'),
        ('Φόρμες αιτημάτων για αγοραστές και πωλητές', 'Buyer and seller inquiry forms'),
        ('Αυτόματες απαντήσεις σε ερωτήσεις για ακίνητα', 'Automated responses to property inquiries'),
        ('Προγραμματισμός επισκέψεων σε ακίνητα', 'Property viewing appointment scheduling'),
        ('Αυτόματο follow-up με ενδιαφερόμενους αγοραστές και ενοικιαστές', 'Automated follow-ups with interested buyers and renters'),
        ('Αξιολόγηση υποψήφιων πελατών και παρακολούθηση σε CRM', 'Lead qualification and CRM pipeline tracking')]),
    (('Car detailing & premium υπηρεσίες αυτοκινήτου', 'Car Detailing & Premium Auto Services'), ('Σύστημα κρατήσεων & επαναλαμβανόμενων πελατών', 'Auto Booking & Repeat Customer System'), [
        ('Online κράτηση υπηρεσίας και προκαταβολή', 'Online service booking and deposit collection'),
        ('Αυτόματες επιβεβαιώσεις και υπενθυμίσεις ραντεβού', 'Automated appointment confirmations and reminders'),
        ('Φόρμες αιτήματος προσφοράς για premium υπηρεσίες', 'Quote request forms for premium services'),
        ('Follow-up μετά την υπηρεσία και υπενθυμίσεις για νέο ραντεβού', 'Service follow-up and repeat booking reminders'),
        ('Αιτήματα για κριτικές στο Google μετά την υπηρεσία', 'Google review requests after completed services'),
        ('Καμπάνιες επανασύνδεσης και εποχικές προσφορές', 'Customer reactivation and seasonal promotion campaigns')]),
    (('Wedding planners & εταιρείες εκδηλώσεων', 'Wedding Planners & Event Companies'), ('Σύστημα αιτημάτων & κρατήσεων εκδηλώσεων', 'Event Inquiry & Booking Conversion System'), [
        ('Premium ιστοσελίδες portfolio και galleries εκδηλώσεων', 'Premium portfolio websites and event galleries'),
        ('Φόρμες αιτήματος με ημερομηνία, προϋπολογισμό και αριθμό καλεσμένων', 'Event inquiry forms with date, budget, and guest-count qualification'),
        ('Αυτόματες απαντήσεις σε νέα αιτήματα', 'Automated responses to new inquiries'),
        ('Προγραμματισμός συναντήσεων', 'Consultation scheduling'),
        ('Αυτόματο follow-up σε προτάσεις και προσφορές', 'Automated proposal and quotation follow-ups'),
        ('Υποδοχή πελατών και ενημερώσεις για την προετοιμασία', 'Client onboarding and event planning updates')]),
    (('Brands εκλεκτών τροφίμων, καφέ & gourmet', 'Specialty Food, Coffee & Gourmet Brands'), ('Σύστημα e-shop & επιβράβευσης πελατών', 'E-Commerce & Customer Loyalty System'), [
        ('Branded e-shops και κατάλογοι προϊόντων', 'Branded e-commerce websites and product catalogs'),
        ('Online παραγγελίες και προπαραγγελίες', 'Online ordering and preorder systems'),
        ('Αυτόματη ανάκτηση εγκαταλελειμμένων καλαθιών', 'Abandoned cart recovery automation'),
        ('Καμπάνιες επιβράβευσης και επαναλαμβανόμενων αγορών', 'Customer loyalty and repeat-purchase campaigns'),
        ('Καμπάνιες για νέα προϊόντα και εποχικές προσφορές', 'New product launch and seasonal promotion campaigns'),
        ('Φόρμες για χονδρική και επαγγελματικές συνεργασίες', 'Wholesale and business partnership inquiry forms')]),
    (('Grooming κατοικιδίων & κτηνιατρεία', 'Pet Grooming & Veterinary Clinics'), ('Σύστημα ραντεβού & διατήρησης για κατοικίδια', 'Pet Appointment & Retention System'), [
        ('Online ραντεβού για grooming και κτηνίατρο', 'Online grooming and veterinary appointment scheduling'),
        ('Αυτόματες υπενθυμίσεις ραντεβού μέσω WhatsApp/SMS', 'Automated appointment reminders via WhatsApp/SMS'),
        ('Υπενθυμίσεις για νέο grooming και τακτικό έλεγχο', 'Grooming rebooking and routine wellness visit reminders'),
        ('Υπενθυμίσεις εμβολίων και πρόληψης για πελάτες του κτηνιατρείου', 'Vaccination and preventive-care reminders for veterinary clients'),
        ('Follow-up σε χαμένα ραντεβού και ακυρώσεις', 'Missed appointment and cancellation follow-ups'),
        ('Αιτήματα για κριτικές στο Google και καμπάνιες διατήρησης πελατών', 'Google review requests and customer retention campaigns')]),
]

# Line icons for INDUSTRIES, same order (24x24, stroke only, drawn in the cube glyphs' style)
IND_ICONS = [
    '<circle cx="6" cy="18" r="3"/><circle cx="18" cy="18" r="3"/><path d="M8.2 16 18 3M15.8 16 6 3"/>',
    '<path d="M7 3C4.5 3 3 5 3 7.5c0 3 1.5 4.5 2 7.5.5 3.5 1 6 2.5 6s1.5-4 2.5-6c.5-1 1.5-1 2 0 1 2 1 6 2.5 6s2-2.5 2.5-6c.5-3 2-4.5 2-7.5C21 5 19.5 3 17 3c-2 0-3 1-5 1S9 3 7 3z"/>',
    '<path d="M12 3s-6 7-6 11a6 6 0 0 0 12 0c0-4-6-11-6-11z"/><path d="M9.5 14.5a2.5 2.5 0 0 0 2.5 2.5"/>',
    '<circle cx="12" cy="5" r="2"/><path d="M4 11l8 1 8-1M12 12v4M12 16l-5 5M12 16l5 5"/>',
    '<path d="M3.5 20.5 13 11M9.5 7.5l3-3 7 7-3 3zM12.5 4.5 11 3"/>',
    '<path d="M12 3v2M12 5 6 21M12 5l6 16M8.3 15h7.4"/>',
    '<path d="M3 6v13M3 15h18v4M21 15v-2a3 3 0 0 0-3-3h-7v5"/><circle cx="7" cy="12" r="1.5"/>',
    '<path d="M6 11V7h12v4M4 11a2 2 0 0 1 2 2v3h12v-3a2 2 0 0 1 4 0v5H2v-5a2 2 0 0 1 2-2zM5 18v2M19 18v2"/>',
    '<path d="M6 4h12l4 5-10 11L2 9zM2 9h20M9 4 7 9l5 11 5-11-2-5"/>',
    '<path d="M12 20s-8-5-8-11a4 4 0 0 1 8-1 4 4 0 0 1 8 1c0 6-8 11-8 11z"/><path d="M6 12h3l1.5-2.5 2 4 1.5-1.5h4"/>',
    '<path d="M4 21V8l8-5 8 5v13M2 21h20M9 21v-6h6v6"/>',
    '<path d="M3 16v-4l2.5-5h13L21 12v4M3 12h18M9 17h6"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/>',
    '<circle cx="9" cy="14" r="5"/><circle cx="15" cy="14" r="5"/><path d="M10 4h4l-2 3z"/>',
    '<path d="M4 9h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM17 10h1.5a2.5 2.5 0 0 1 0 5H17M8 3c0 1.5 1 1.5 1 3M12 3c0 1.5 1 1.5 1 3M3 21h16"/>',
    '<circle cx="8" cy="6.5" r="1.8"/><circle cx="16" cy="6.5" r="1.8"/><circle cx="4.5" cy="11.5" r="1.8"/><circle cx="19.5" cy="11.5" r="1.8"/><path d="M12 12c-3 0-5.5 4-5.5 6 0 1.5 1.5 2 3 1.5s3.5-.5 5 0 3 0 3-1.5c0-2-2.5-6-5.5-6z"/>',
]
assert len(IND_ICONS) == len(INDUSTRIES)
# Contact-form category for each industry (index into the cats list in Page.form()), same order
IND_CATS = [0, 1, 1, 0, 0, 0, 6, 3, 3, 1, 0, 0, 0, 4, 1]
assert len(IND_CATS) == len(INDUSTRIES)

class Page:
    def __init__(s, lang): s.l = lang
    def t(s, el, en): return en if s.l == 'en' else el
    @property
    def pre(s): return '/en' if s.l == 'en' else ''
    def home(s, frag=''): return (s.pre + '/' if s.l == 'en' else '/') + frag
    def prices(s): return s.pre + '/prices.html'

    # ----- shared parts -----
    def head(s, title, desc, path_el, path_en, og, ld, noindex=False):
        t = s.t; canon = SITE + (path_en if s.l == 'en' else path_el)
        links = '<meta name="robots" content="noindex">' if noindex else f'''<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="el" href="{SITE}{path_el}"><link rel="alternate" hreflang="en" href="{SITE}{path_en}"><link rel="alternate" hreflang="x-default" href="{SITE}{path_el}">'''
        return f'''<!doctype html>
<html lang="{s.l}" class="nojs">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#09090A"><meta name="color-scheme" content="dark">
{links}
<meta property="og:type" content="website"><meta property="og:site_name" content="Athens Digital Frame"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="{'en_GB' if s.l=='en' else 'el_GR'}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/notoserifdisplay-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/notoserifdisplay-italic-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/marcellus.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS}">
<script src="{FLAG}"></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">{t('Μετάβαση στο περιεχόμενο','Skip to content')}</a>
'''
    def header(s, cur='', path=''):   # path: this page's Greek path, when it is not home or prices
        t = s.t; H = s.home
        items = [('services', t('Υπηρεσίες', 'Services')), ('industries', t('Κλάδοι', 'Industries')), ('projects', t('Projects', 'Projects')), ('process', t('Διαδικασία', 'Process')),
                 ('pricing', t('Τιμές', 'Pricing')), ('about', t('Το στούντιο', 'About')), ('contact', t('Επικοινωνία', 'Contact'))]
        pages = {'pricing': ('prices', s.prices()), 'industries': ('industries', s.pre + '/industries.html')}   # nav items that are pages, not home sections
        def href(k): return pages[k][1] if k in pages else H('#' + k)
        nav = ''.join(f'<a href="{href(k)}"{" aria-current=page" if k in pages and pages[k][0] == cur else ""}>{esc(n)}</a>' for k, n in items)
        sheet = ''.join(f'<a class="l" href="{href(k)}">{esc(n)}<span aria-hidden="true">→</span></a>' for k, n in items)
        path = path or ('/prices.html' if cur == 'prices' else '/'); other = path if s.l == 'en' else '/en' + path
        ol, on = ('EL', 'Ελληνικά') if s.l == 'en' else ('EN', 'English')
        return f'''<header class="hd"><i class="pg" aria-hidden="true"></i><div class="wrap in">
<a class="brand" href="{H()}" aria-label="Athens Digital Frame">{LOGO}<span translate="no">Athens Digital Frame</span></a>
<nav class="nav" aria-label="{t('Κύριο μενού','Main')}">{nav}</nav>
<div class="right"><a class="lang" href="{other}" hreflang="{ol.lower()}" lang="{ol.lower()}" aria-label="{ol}, {on}">{ol}</a>
<a class="btn gold" href="{H('#contact')}"><span class="cta-long">{t('Ζήτησε δωρεάν demo','Request a free demo')}</span><span class="cta-short">Demo</span>{ARROW}</a>
<button class="burger" id="burger" type="button" aria-expanded="false" aria-controls="sheet" aria-label="{t('Άνοιγμα μενού','Open menu')}"><i></i><i></i><i></i></button></div>
</div></header>
<div class="sheet" id="sheet">{sheet}<a class="btn gold" href="{H('#contact')}">{t('Ζήτησε δωρεάν demo','Request a free demo')} {ARROW}</a></div>
<main id="main">
'''
    def footer(s, scripts=''):
        t = s.t; H = s.home
        return f'''</main>
<footer class="ft2"><div class="wrap"><div class="g">
<div><a class="brand" href="{H()}" aria-label="Athens Digital Frame">{LOGO}<span translate="no">Athens Digital Frame</span></a>
<p>{t('Ψηφιακό στούντιο στην Αθήνα. Ιστοσελίδες και e-shops για επιχειρήσεις που θέλουν να ξεχωρίζουν.','A digital studio in Athens. Websites and e-shops for businesses that want to stand out.')}</p></div>
<div><h4>{t('Πλοήγηση','Navigate')}</h4><ul><li><a href="{s.pre}/industries.html">{t('Κλάδοι','Industries')}</a></li><li><a href="{H('#projects')}">Projects</a></li><li><a href="{H('#process')}">{t('Διαδικασία','Process')}</a></li><li><a href="{s.prices()}">{t('Τιμές','Pricing')}</a></li><li><a href="{H('#about')}">{t('Το στούντιο','About')}</a></li><li><a href="{H('#faq')}">FAQ</a></li></ul></div>
<div><h4>{t('Υπηρεσίες','Services')}</h4><ul><li><a href="{H('#pricing')}">{t('Ιστοσελίδες επιχειρήσεων','Business websites')}</a></li><li><a href="{H('#pricing')}">E-shops</a></li><li><a href="{H('#pricing')}">{t('Custom λύσεις','Custom solutions')}</a></li></ul>
<h4 style="margin-top:28px">{t('Νομικά','Legal')}</h4><ul><li><a href="{s.pre}/privacy.html">{t('Πολιτική απορρήτου','Privacy policy')}</a></li><li><span class="soon" title="{t('Δεν έχει δημοσιευτεί ακόμα','Not published yet')}">{t('Όροι χρήσης (σύντομα)','Terms (coming soon)')}</span></li></ul></div>
<div><h4>{t('Επικοινωνία','Contact')}</h4><ul><li><a href="{IG}" rel="noopener" target="_blank">Instagram @athens.digitalframe</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li></ul></div>
</div><p class="ft-mark rv" aria-hidden="true" translate="no">Athens Digital Frame</p><div class="base"><span>© <span id="yr">2026</span> Athens Digital Frame · {t('Οι τιμές δεν υπόκεινται σε ΦΠΑ.','Prices are not subject to VAT.')}</span><span>{t('Αθήνα, Ελλάδα','Athens, Greece')}</span></div></div></footer>
<script src="{JS}" defer></script>{scripts}
</body></html>
'''
    def form(s):
        t = s.t
        cats = [('Υπηρεσίες / επαγγελματίας', 'Services / professional'), ('Ιατρείο / υγεία', 'Clinic / health'), ('Δικηγορικό / λογιστικό', 'Legal / accounting'),
                ('Κατάστημα / e-shop', 'Shop / e-shop'), ('Εστίαση / καφέ', 'Food / café'), ('Δημιουργός / freelancer', 'Creator / freelancer'), ('Άλλο', 'Other')]
        opts = ''.join(f'<option value="{esc(en if s.l=="en" else el)}">{esc(en if s.l=="en" else el)}</option>' for el, en in cats)
        return f'''<form class="lf" id="leadform" novalidate aria-labelledby="formh">
<h3 id="formh" style="font-size:var(--fs-2)">{t('Πες μας για την επιχείρησή σου','Tell us about your business')}</h3>
<div class="two"><div class="f"><label for="lf-n">{t('Ονοματεπώνυμο','Full name')}</label><input id="lf-n" autocomplete="name" required maxlength="60" aria-describedby="lf-n-e"><p class="err" id="lf-n-e" role="alert"></p></div>
<div class="f"><label for="lf-b">{t('Όνομα επιχείρησης','Business name')}</label><input id="lf-b" autocomplete="organization" required maxlength="80" aria-describedby="lf-b-e"><p class="err" id="lf-b-e" role="alert"></p></div></div>
<div class="f"><label for="lf-k">{t('Κατηγορία επιχείρησης','Business category')}</label><select id="lf-k"><option value="">{t('Επίλεξε…','Choose…')}</option>{opts}</select></div>
<fieldset class="f"><legend>{t('Προτιμώμενος τρόπος επικοινωνίας','Preferred contact method')}</legend><div class="radios">
<label><input type="radio" name="m" value="email" checked><span>Email</span></label><label><input type="radio" name="m" value="phone"><span>{t('Τηλεφωνική κλήση','Phone call')}</span></label></div></fieldset>
<div class="f"><label for="lf-c" id="lf-c-l">Email</label><input id="lf-c" spellcheck="false" type="email" inputmode="email" autocomplete="email" required maxlength="80" aria-describedby="lf-c-e"><p class="err" id="lf-c-e" role="alert"></p></div>
<div class="f"><label for="lf-d">{t('Περιγραφή project','Project description')} <span class="opt">({t('προαιρετικό','optional')})</span></label><textarea id="lf-d" maxlength="600"></textarea></div>
<div class="status" role="status" aria-live="polite" hidden></div>
<div class="btns"><button class="btn gold" type="submit"><span class="bl">{t('Ζήτησε δωρεάν demo','Request a free demo')}</span>{ARROW}</button></div>
<p class="small">{t('Δεν υπάρχει server: η φόρμα ανοίγει το email σου με έτοιμο μήνυμα. Τίποτα δεν στέλνεται μέχρι να πατήσεις αποστολή εκεί.','There is no server: the form opens your email app with a ready message. Nothing is sent until you press send there.')}</p>
</form>'''

    def frame(s, inner, vt=''):   # vt: view-transition name shared by the home preview and its case-study preview
        return f'<div class="fr"{f" style=view-transition-name:{vt}" if vt else ""}>{inner}<i class="mk a"></i><i class="mk b"></i><i class="mk c"></i><i class="mk d"></i></div>'
    def browser(s, img, url, alt, w=1200, h=630, eager=False):
        return f'<div class="browser"><div class="bar"><i></i><i></i><i></i><span>{url}</span></div><img src="/assets/{img}" width="{w}" height="{h}" alt="{esc(alt)}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async"></div>'
    def phone(s, img, alt, eager=False):
        return f'<div class="phone"><img src="/assets/{img}" width="390" height="844" alt="{esc(alt)}" {"" if eager else "loading=lazy"} decoding="async"></div>'

    # ----- HOME -----
    def cube(s):
        """Hero cube. The list and the texts are the accessible content; the 3D object repeats them and is hidden from assistive tech."""
        t = s.t; faces = lst = descs = ''
        for i, (tel, ten, xel, xen, g) in enumerate(SERVICES):
            n = f'{i + 1:02d}'; name = esc(t(tel, ten))
            faces += f'<div class="cb-face" data-f="{i}"><span class="cb-n">{n}</span><svg class="cb-g" viewBox="0 0 100 100">{g}</svg><span class="cb-t">{name}</span><span class="cb-b">ADF</span>{"<div class=cb-plate></div>" if i == 0 else ""}</div>'
            lst += f'<li><button type="button" aria-pressed="false"><i>{n}</i>{name}</button></li>'
            descs += f'<p><b>{name}.</b> {esc(t(xel, xen))}</p>'
        return f'''<div class="cb-wrap">
<div class="cb" id="cube-stage" data-logo="/assets/df-logo-1024.jpg" aria-hidden="true"><div class="cb-cube" id="cube">{faces}</div><div class="cb-floor"></div></div>
<button type="button" class="cb-reset" id="cube-reset" hidden>{t('Επαναφορά','Reset view')}</button>
<ol class="cb-list" id="cube-svc" aria-label="{t('Υπηρεσίες','Services')}">{lst}</ol>
<div class="cb-descs" id="cube-descs" aria-live="polite"><p class="cb-hint is-on">{t('Γύρισε τον κύβο ή διάλεξε υπηρεσία.','Turn the cube or pick a service.')}</p>{descs}</div>
</div>'''

    def build_home(s):
        t = s.t
        faqcats = [(t('Ιστοσελίδες', 'Websites'), [1, 3, 4]), ('E-commerce', [10, 11, 12, 13]), (t('Τιμές', 'Pricing'), [0, 5, 14]),
                   (t('Hosting & συντήρηση', 'Hosting & maintenance'), [8, 9]), (t('Διαδικασία', 'Process'), [2, 6]), (t('Ιδιοκτησία & υποστήριξη', 'Ownership & support'), [7, 15])]
        pick = lambda p: p[1] if s.l == 'en' else p[0]
        tabs = f'<div class="fq-tabs" role="group" aria-label="{t("Φίλτρο ερωτήσεων", "Filter questions")}"><button type="button" aria-pressed="true" data-cat="all">{t("Όλες", "All")}</button>' + ''.join(f'<button type="button" aria-pressed="false" data-cat="{n}">{esc(title)}</button>' for n, (title, _) in enumerate(faqcats)) + '</div>'
        faq = ''
        for n, (title, idx) in enumerate(faqcats):
            faq += f'<div class="fcat rv" data-cat="{n}"><h3>{esc(title)}</h3>' + ''.join(f'<details><summary>{esc(pick(QA[i][0]))}</summary><div class="ans"><p>{esc(pick(QA[i][1]))}</p></div></details>' for i in idx) + '</div>'
        def panel(pid, steps, hidden, note):
            li = ''.join(f'<li><span class="dot" aria-hidden="true">{i+1}</span><span class="day">{esc(pick(st[0]))}</span><h3>{names[i]}</h3><p>{esc(pick(st[2]))}</p></li>' for i, st in enumerate(steps))
            return f'<div class="panel" id="{pid}" role="tabpanel" aria-labelledby="{pid}-t"{" hidden" if hidden else ""}><ol class="steps">{li}</ol><p class="note">{note}</p></div>'
        names = ['Discover', 'Concept', 'Design &amp; Build', 'Refine &amp; Test', 'Launch']
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "ProfessionalService", "@id": SITE + "/#org", "name": "Athens Digital Frame", "url": SITE + "/", "image": SITE + "/og-v5.jpg", "logo": SITE + "/assets/df-mark.png",
             "description": t('Ψηφιακό στούντιο στην Αθήνα: ιστοσελίδες και e-shops για επιχειρήσεις.', 'Digital studio in Athens: websites and e-shops for businesses.'),
             "email": MAIL, "sameAs": [IG], "areaServed": "Athens, Greece", "address": {"@type": "PostalAddress", "addressLocality": "Athens", "addressCountry": "GR"},
             "knowsLanguage": ["el", "en"],
             "hasOfferCatalog": {"@type": "OfferCatalog", "name": t('Υπηρεσίες', 'Services'), "itemListElement": [
                 {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t(a, b), "description": t(c, d)}} for a, b, c, d, _ in SERVICES]}},
            {"@type": "WebSite", "name": "Athens Digital Frame", "url": SITE + "/", "inLanguage": s.l},
            {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": pick(QA[i][0]), "acceptedAnswer": {"@type": "Answer", "text": pick(QA[i][1])}} for _, idx in faqcats for i in idx]}]}
        out = s.head(t('Athens Digital Frame | Ιστοσελίδες & e-shops στην Αθήνα', 'Athens Digital Frame | Websites & e-shops in Athens'),
                     t('Ψηφιακό στούντιο στην Αθήνα. Σύγχρονες ιστοσελίδες από 300€ και e-shops, με δωρεάν demo πριν από οποιαδήποτε πληρωμή.', 'A digital studio in Athens. Modern websites from €300 and e-shops, with a free demo before any payment.'),
                     '/', '/en/', 'og-v5.jpg' if s.l == 'el' else 'og-en-v3.jpg', ld)
        out += s.header()
        out += f'''<section class="hero dark"><div class="wrap grid">
<div>
<h1 class="h1">{t('<span class="hw">Ιστοσελίδες,</span> <em class="hw">προσεκτικά</em> <span class="hw">χτισμένες.</span>','<span class="hw">Websites,</span> <em class="hw">thoughtfully</em> <span class="hw">constructed.</span>')}</h1>
<p class="lead">{t('Σχεδιάζουμε και κατασκευάζουμε σύγχρονες ιστοσελίδες και e-shops για επιχειρήσεις που θέλουν να ξεχωρίζουν.','We design and build modern websites and e-shops for businesses that want to stand out.')}</p>
<div class="btns"><a class="btn gold" href="#contact">{t('Ζήτησε δωρεάν demo','Request a free demo')} {ARROW}</a><a class="btn" href="#projects">{t('Ανακάλυψε τα projects','Explore the projects')} {ARROW}</a></div>
<div class="meta"><div><b>3–5</b>{t('ημέρες έως το live','days to go live')}</div><div><b>300€</b>{t('ιστοσελίδα, εφάπαξ','website, one-time')}</div><div><b>0€</b>{t('πριν δεις το demo','before you see the demo')}</div></div></div>
{s.cube()}
</div></section>
<section class="sec paper" id="studio" aria-labelledby="advh"><div class="wrap">
<div class="sechead rv"><div><p class="eyebrow">01 — {t('Γιατί εμάς','Why us')}</p><h2 class="h2" id="advh">{t('Σχεδιασμένο με προσοχή. Φτιαγμένο για την επιχείρησή σου.','Thoughtfully made. Built for your business.')}</h2></div></div>
<ul class="adv">
<li class="rv"><span class="n">01</span><h3>{t('Προσεγμένος σχεδιασμός','Thoughtful design')}</h3><p>{t('Πρώτα για κινητό, με καθαρή δομή και γρήγορη φόρτωση. Ελέγχουμε την ταχύτητα σε κινητό πριν βγει live.','Mobile-first, with a clear structure and fast loading. We check mobile speed before launch.')}</p></li>
<li class="rv d1"><span class="n">02</span><h3>{t('Φτιαγμένο για επιχειρήσεις','Built for business')}</h3><p>{t('Φόρμα επικοινωνίας, Google Maps και βασικό local SEO, ώστε οι πελάτες να σε βρίσκουν και να σε προσεγγίζουν εύκολα.','A contact form, Google Maps and local SEO basics, so customers can find and reach you easily.')}</p></li>
<li class="rv d2"><span class="n">03</span><h3>{t('Προσωπική συνεργασία','Personal collaboration')}</h3><p>{t('Μικρό στούντιο στην Αθήνα: μιλάς απευθείας με όσους φτιάχνουν το site σου, χωρίς ενδιάμεσους.','A small Athens studio: you talk directly to the people building your site, with no middlemen.')}</p></li>
<li class="rv d3"><span class="n">04</span><h3>{t('Διαφανείς τιμές','Transparent pricing')}</h3><p>{t('Ξεκάθαρες τιμές, χωρίς κρυφά κόστη, και δωρεάν demo πριν από οποιαδήποτε πληρωμή.','Clear prices, no hidden costs, and a free demo before any payment.')}</p></li></ul>
</div></section>
<section class="sec" id="services" aria-labelledby="svch"><div class="wrap">
<div class="sechead rv"><div><p class="eyebrow">02 — {t('Υπηρεσίες','Services')}</p><h2 class="h2" id="svch">{t('Έξι πλευρές ενός στούντιο.','Six sides of one studio.')}</h2></div></div>
<ol class="caps idx">{''.join(f'<li class="rv"><span class="n">{i + 1:02d}</span><h3>{esc(t(a, b))}</h3><p>{esc(t(c, d))}</p></li>' for i, (a, b, c, d, _) in enumerate(SERVICES))}</ol>
<div class="btns rv" style="margin-top:32px"><a class="btn" href="{s.pre}/industries.html">{t('Λύσεις ανά κλάδο', 'Services by industry')} {ARROW}</a></div>
</div></section>
<section class="sec paper" id="projects" aria-labelledby="projh"><div class="wrap">
<div class="sechead rv"><div><p class="eyebrow">03 — Projects</p><h2 class="h2" id="projh">{t('Projects, σχεδιασμένα από εμάς.','Projects, designed by us.')}</h2></div>
<p class="lead">{t('Φανταστικές εταιρείες χωρίς πραγματικό πελάτη. Τα φτιάξαμε για να δείξουμε πώς δουλεύουμε.','Fictional companies with no real client. We made them to show how we work.')}</p></div>
{''.join(s.work(i, k) for i, k in enumerate(CASES))}
<p class="more rv">{t('Περισσότερα demo concepts έρχονται σύντομα.','More demo concepts are coming soon.')}</p>
</div></section>
<section class="sec dark" id="process" aria-labelledby="proch"><div class="wrap">
<div class="sechead rv"><div><p class="eyebrow">04 — {t('Διαδικασία','Process')}</p><h2 class="h2" id="proch">{t('Από το brief ως το live, σε πέντε βήματα.','From brief to live, in five steps.')}</h2></div><p class="lead">{t('Δύο δρόμοι, ίδια απλά βήματα. Το demo έρχεται πριν από οποιαδήποτε πληρωμή.','Two paths, the same simple steps. The demo comes before any payment.')}</p></div>
<div class="tabs" role="tablist" aria-label="{t('Ιστοσελίδα ή e-shop','Website or e-shop')}"><button role="tab" id="p-site-t" aria-selected="true" aria-controls="p-site" type="button">{t('Ιστοσελίδα','Website')}</button><button role="tab" id="p-shop-t" aria-selected="false" aria-controls="p-shop" type="button">E-shop</button></div>
{panel('p-site', SITE_STEPS, False, t('Ιστοσελίδα: live σε 3–5 ημέρες. Συνδέουμε domain και hosting, και οι πρώτες 30 ημέρες τεχνικής υποστήριξης είναι δωρεάν. Η μηνιαία υποστήριξη είναι προαιρετική.','Website: live in 3–5 days. We connect domain and hosting, and the first 30 days of technical support are free. Monthly support is optional.'))}
{panel('p-shop', SHOP_STEPS, True, t('E-shop: live σε 3–5 ημέρες, με δοκιμαστική παραγγελία πριν ανοίξει. Μετά την παράδοση το κατάστημα είναι δικό σου: προσθέτεις μόνος σου προϊόντα με τα βίντεο οδηγιών και έχεις 30 ημέρες δωρεάν τεχνικής υποστήριξης.','E-shop: live in 3–5 days, with a test order before it opens. After handover the store is yours: you add products yourself using the video tutorials, with 30 days of free technical support.'))}
</div></section>
<section class="sec" id="pricing" aria-labelledby="prh"><div class="wrap">
<div class="sechead rv"><div><p class="eyebrow">05 — {t('Τιμές','Pricing')}</p><h2 class="h2" id="prh">{t('Ξεκάθαρες τιμές. Τίποτα κρυφό.','Clear prices. Nothing hidden.')}</h2></div><p class="lead">{t('Εφάπαξ, επαναλαμβανόμενα, υποχρεωτικά και προαιρετικά κόστη, ξεχωριστά.','One-time, recurring, mandatory and optional costs, kept apart.')}</p></div>
{s.plans()}
<p class="vat">{t('Οι τιμές δεν υπόκεινται σε ΦΠΑ. Πιο σύνθετα sites τιμολογούνται ανάλογα με την πολυπλοκότητα.','Prices are not subject to VAT. More complex sites are quoted by complexity.')}</p>
<div class="btns" style="margin-top:32px"><a class="btn" href="{s.prices()}">{t('Δες όλες τις τιμές','See all pricing')} {ARROW}</a><a class="btn" href="#contact">{t('Ζήτησε δωρεάν demo','Request a free demo')} {ARROW}</a></div>
</div></section>
<section class="sec paper" id="about" aria-labelledby="abh"><div class="wrap why">
<div class="rv"><p class="eyebrow">06 — {t('Το στούντιο','About')}</p><h2 class="h2" id="abh">{t('Ένα μικρό στούντιο στην Αθήνα.','A small studio in Athens.')}</h2>
<div class="txt"><p>{t('Η Athens Digital Frame φτιάχνει ιστοσελίδες και e-shops για τοπικές επιχειρήσεις. Δουλεύουμε σε μικρή κλίμακα, ώστε κάθε project να έχει την προσοχή που του αναλογεί και να μιλάς πάντα απευθείας με εμάς.','Athens Digital Frame builds websites and e-shops for local businesses. We work at a small scale so every project gets the attention it deserves and you always talk to us directly.')}</p>
</div>
<p class="pull">{t('Ένα site που ξέρεις ότι φτιάχτηκε για σένα.','A site you know was made for you.')}</p>
<ul class="facts"><li><b>{t('Έδρα','Base')}</b><span>{t('Αθήνα, Ελλάδα','Athens, Greece')}</span></li><li><b>{t('Γλώσσες','Languages')}</b><span>{t('Ελληνικά και English','Greek and English')}</span></li><li><b>Instagram</b><span><a href="{IG}" target="_blank" rel="noopener">@athens.digitalframe</a></span></li></ul></div>
<dl class="rv d1 pts"><dt>{t('Φιλοσοφία','Philosophy')}</dt><dd>{t('Κάθε επιχείρηση χρειάζεται ένα site που εξηγεί καθαρά τι κάνει και κάνει εύκολο το επόμενο βήμα. Αυτό σχεδιάζουμε πρώτα, πριν από τα στολίδια.','Every business needs a site that explains clearly what it does and makes the next step easy. We design that first, before the decoration.')}</dd>
<dt>{t('Οργανωμένη διαδικασία','Organised process')}</dt><dd>{t('Πέντε σαφή βήματα, live σε 3–5 ημέρες.','Five clear steps, live in 3–5 days.')}</dd></dl>
</div></section>
<section class="sec" id="faq" aria-labelledby="fqh"><div class="wrap faq">
<div class="side rv"><p class="eyebrow">07 — FAQ</p><h2 class="h2" id="fqh">{t('Πριν μας στείλεις μήνυμα.','Before you message us.')}</h2>{tabs}</div><div>{faq}</div>
</div></section>
<section class="sec dark" id="contact" aria-labelledby="cth"><div class="wrap"><div class="fr closing">{LOGO}<div class="contact">
<div class="rv"><p class="eyebrow">08 — {t('Επικοινωνία','Contact')}</p><h2 class="h2" id="cth">{t('Δες πώς θα φαινόταν το δικό σου site.','See how your own site would look.')}</h2><p class="lead" style="margin-top:20px">{t('Το δωρεάν demo έρχεται πριν από οποιαδήποτε πληρωμή. Δεν σου αρέσει; Δεν πληρώνεις τίποτα.','The free demo comes before any payment. Do not like it? You pay nothing.')}</p>
<div class="ways"><a href="{DM}" target="_blank" rel="noopener"><span>Instagram DM</span><span>@athens.digitalframe</span></a><a href="mailto:{MAIL}"><span>Email</span><span>{MAIL}</span></a></div></div>
<div class="rv d1">{s.form()}</div>
</div><i class="mk a"></i><i class="mk b"></i><i class="mk c"></i><i class="mk d"></i></div></div></section>
'''
        out += s.navcube()
        out += s.footer(''.join(f'\n<script src="{u}" defer></script>' for u in CUBE))
        return out

    # ----- PRICES -----
    def plans(s):
        """Home pricing: the three packages side by side with the same rows, so they compare line by line.
        Every figure and note is copied from the previous services and pricing blocks; change prices only with the owner."""
        t = s.t
        once = f'<span class="tag2 opt">{t("Εφάπαξ", "One-time")}</span>'
        ft = lambda *xs: '<ul class="ft">' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'
        sm = lambda *xs: ft(*xs).replace('"ft"', '"ft sm"')
        rows = [t('Εφάπαξ', 'One-time'), t('Κόστος λειτουργίας', 'Operating costs'), t('Περιλαμβάνει', 'Included'), t('Προαιρετικά', 'Optional'), t('Πρώτο έτος', 'First year')]
        def support(price, name, desc, items, note):
            return (f'<span class="op"><b>{price} / {t("μήνα", "month")}</b><span class="tag2 opt">{t("Προαιρετική υπηρεσία · Χωρίς ετήσια δέσμευση", "Optional service · No annual commitment")}</span></span>'
                    f'<span class="on">{name}</span><span class="s">{desc}</span><span class="sub inc">{t("Περιλαμβάνει:", "Includes:")}</span>' + ft(*items) + f'<span class="s note">{note}</span>')
        def upgrades(items, note):
            return ('<ul class="opts">' + ''.join(f'<li><span class="op"><b>{p}</b>{once}</span><span class="on">{n}</span><span class="s">{d}</span></li>' for p, n, d in items) + f'</ul><span class="s note">{note}</span>')
        def summary(price, name, more, anchor):
            return (f'<b>{price} / {t("μήνα", "month")}</b> {name}<span class="tag2 opt">{t("Προαιρετικό", "Optional")}</span>'
                    f'<span class="s">{more}</span><a class="btn tl" href="#{anchor}">{t("Λεπτομέρειες", "Details")} {ARROW}</a>')
        def xtra(anchor, name, sup, upg):
            return (f'<div class="plan xtra rv" id="{anchor}"><h3>{name} · {t("Προαιρετικές υπηρεσίες", "Optional services")}</h3><dl>'
                    f'<div><dt>{t("Προαιρετική μηνιαία υποστήριξη", "Optional monthly support")}</dt><dd>{sup}</dd></div><div><dt>{t("Προαιρετικές αναβαθμίσεις", "Optional upgrades")}</dt><dd>{upg}</dd></div></dl></div>')
        cta = f'<a class="btn cta" href="#contact">{t("Ζήτησε δωρεάν demo", "Get a free demo")} {ARROW}</a>'
        SITE_N, SHOP_N = t('Ιστοσελίδα επιχείρησης', 'Business website'), 'E-commerce'
        sup_w = support('20€', 'Website Support &amp; Care', t('Για επιχειρήσεις που επιθυμούν συνεχή τεχνική υποστήριξη και φροντίδα της ιστοσελίδας τους.', 'For businesses that want ongoing technical support and care for their website.'),
                        (t('Τεχνική υποστήριξη στα ελληνικά', 'Technical support in Greek'), t('Μηνιαίος έλεγχος λειτουργίας ιστοσελίδας', 'Monthly website health check'), t('Έλεγχος ασφάλειας και συμβατότητας', 'Security and compatibility check'),
                         t('Ενημερώσεις όπου απαιτούνται', 'Updates where needed'), t('Μηνιαία αντίγραφα ασφαλείας', 'Monthly backups'), t('Έλεγχος φόρμας επικοινωνίας και συνδέσμων', 'Contact form and link check'),
                         t('Έως 20 λεπτά μικρών αλλαγών σε κείμενα και φωτογραφίες τον μήνα', 'Up to 20 minutes of small text and photo changes per month'), t('Απάντηση εντός 2 εργάσιμων ημερών', 'Reply within 2 working days')),
                        t('Εργασίες που υπερβαίνουν το συμφωνημένο πλαίσιο υποστήριξης πραγματοποιούνται κατόπιν ξεχωριστής προσφοράς. Ο χρόνος απάντησης αφορά την πρώτη απάντηση και όχι εγγυημένο χρόνο επίλυσης.', 'Work beyond the agreed support scope is quoted separately. The response time refers to the first reply, not a guaranteed resolution time.'))
        upg_w = upgrades((('150€', 'Advanced Local SEO', t('Βελτιστοποίηση τοπικής προβολής στο Google, έρευνα λέξεων-κλειδιών και Google Business Profile.', 'Local visibility on Google, keyword research and Google Business Profile.')),
                          (t('Από 100€', 'From 100€'), 'Online Booking System', t('Σύστημα online κρατήσεων και διαχείρισης ραντεβού, ώστε οι πελάτες σας να μπορούν να κλείνουν ραντεβού εύκολα, απευθείας από την ιστοσελίδα σας, 24/7.', 'Online booking and appointment management, so your customers can book easily, straight from your website, 24/7.')),
                          (t('Από 150€', 'From 150€'), 'Custom Features &amp; Design', t('Συστήματα κρατήσεων, διαδραστικά στοιχεία, προηγμένες λειτουργίες και εξατομικευμένες λύσεις σύμφωνα με τις ανάγκες της επιχείρησής σας.', 'Booking systems, interactive elements, advanced features and tailored solutions built around your business needs.'))),
                         t('Επιπλέον σελίδες: 50€/σελίδα. Το Online Booking System από 100€ αφορά τη ρύθμιση και σύνδεση μιας τυπικής λύσης κρατήσεων τρίτου παρόχου· εξατομικευμένα συστήματα κρατήσεων, προηγμένες λειτουργίες και συνδρομές τρίτων χρεώνονται χωριστά. Η τελική τιμή των προαιρετικών αναβαθμίσεων εξαρτάται από την έκταση και την πολυπλοκότητα των εργασιών. Τυχόν χρεώσεις τρίτων παρόχων δεν περιλαμβάνονται.', 'Extra pages: 50€/page. The Online Booking System from 100€ covers setting up and connecting a standard third-party booking tool; fully custom booking systems, advanced features and third-party subscriptions are priced separately. The final price of optional upgrades depends on the scope and complexity of the work. Any third-party provider fees are not included.'))
        sup_e = support('30€', 'Technical Support &amp; Care', t('Για επιχειρήσεις που επιθυμούν να έχουν έναν αξιόπιστο τεχνικό συνεργάτη δίπλα τους μετά την παράδοση του e-shop.', 'For businesses that want a reliable technical partner by their side after the e-shop is handed over.'),
                        (t('Τεχνική υποστήριξη στα ελληνικά', 'Technical support in Greek'), t('Αντιμετώπιση τεχνικών προβλημάτων', 'Fixing technical problems'), t('Μηνιαίος έλεγχος λειτουργίας e-shop', 'Monthly e-shop health check'), t('Έλεγχος διασυνδέσεων και εφαρμογών', 'Checking integrations and apps'),
                         t('Έλεγχος συμβατότητας theme', 'Theme compatibility check'), t('Έως 30 λεπτά μικρών αλλαγών ή τεχνικής βοήθειας τον μήνα', 'Up to 30 minutes of small changes or technical help per month'), t('Απάντηση εντός 2 εργάσιμων ημερών', 'Reply within 2 working days')),
                        t('Η καθημερινή διαχείριση προϊόντων, παραγγελιών και αποθεμάτων πραγματοποιείται από τον ιδιοκτήτη του e-shop. Εργασίες που υπερβαίνουν το συμφωνημένο πλαίσιο υποστήριξης πραγματοποιούνται κατόπιν ξεχωριστής προσφοράς. Ο χρόνος απάντησης αφορά την πρώτη απάντηση και όχι εγγυημένο χρόνο επίλυσης.', 'Day-to-day management of products, orders and stock is done by the e-shop owner. Work beyond the agreed support scope is quoted separately. The response time refers to the first reply, not a guaranteed resolution time.'))
        upg_e = upgrades((('150€', 'Advanced SEO', t('Εξειδικευμένη βελτιστοποίηση προϊόντων και κατηγοριών για καλύτερη οργανική προβολή στις μηχανές αναζήτησης.', 'Specialised optimisation of products and categories for better organic visibility in search engines.')),
                          (t('Από 100€', 'From 100€'), 'Professional Product Catalog', t('Επαγγελματική καταχώρηση επιπλέον προϊόντων, δημιουργία περιγραφών, επεξεργασία φωτογραφιών και οργάνωση καταλόγου.', 'Professional listing of additional products, description writing, photo editing and catalogue organisation.')),
                          (t('Από 150€', 'From 150€'), 'Custom Features &amp; Design', t('Εξατομικευμένες λειτουργίες, διαδραστικά στοιχεία και προηγμένες σχεδιαστικές λύσεις σύμφωνα με τις ανάγκες της επιχείρησής σας.', 'Tailored features, interactive elements and advanced design solutions built around your business needs.'))),
                         t('Οι προαιρετικές υπηρεσίες χρεώνονται εφάπαξ. Η τελική τιμή εξαρτάται από τον όγκο και την πολυπλοκότητα των εργασιών. Τυχόν χρεώσεις τρίτων παρόχων δεν περιλαμβάνονται.', 'Optional services are charged once. The final price depends on the volume and complexity of the work. Any third-party provider fees are not included.'))
        P = [
            (SITE_N, t('Για επαγγελματίες και επιχειρήσεις που επιθυμούν μια σύγχρονη, επαγγελματική ψηφιακή παρουσία που ενισχύει την αξιοπιστία τους και προσελκύει νέους πελάτες.', 'For professionals and businesses that want a modern, professional online presence that builds trust and attracts new customers.'),
             [f'<b>300€</b> {t("κατασκευή &amp; εγκατάσταση", "build &amp; setup")}',
              f'<b>50€ / {t("έτος", "year")}</b> Hosting &amp; Domain <span class="tag2">{t("Ετήσιο κόστος λειτουργίας", "Annual operating cost")}</span><span class="s">{t("Φιλοξενία ιστοσελίδας, ανανέωση domain και πιστοποιητικό SSL.", "Website hosting, domain renewal and SSL certificate.")}</span>',
              sm(t('Επαγγελματικός σχεδιασμός σύμφωνα με την ταυτότητα της επιχείρησης', 'Professional design that follows your brand identity'), t('Έως 3 σελίδες', 'Up to 3 pages'), t('Responsive σχεδιασμός για κινητά, tablets και υπολογιστές', 'Responsive design for phones, tablets and computers'),
                 t('Βελτιστοποίηση ταχύτητας φόρτωσης', 'Page speed optimisation'), t('Φόρμα επικοινωνίας και Google Maps', 'Contact form and Google Maps'), t('Σύνδεση με social media', 'Social media links'), t('Βασικό Local SEO', 'Local SEO basics'),
                 t('Βασική επιμέλεια περιεχομένου', 'Basic content editing'), t('Πιστοποιητικό ασφαλείας SSL', 'SSL security certificate'), t('Εκπαίδευση στη διαχείριση, όπου υποστηρίζεται', 'Management training, where supported'), t('30 ημέρες δωρεάν τεχνικής υποστήριξης μετά την παράδοση', '30 days of free technical support after handover')),
              summary('20€', 'Website Support &amp; Care', t('Και εφάπαξ αναβαθμίσεις από 100€: Local SEO, online κρατήσεις, custom λειτουργίες. Επιπλέον σελίδες 50€/σελίδα.', 'Plus one-time upgrades from 100€: local SEO, online booking, custom features. Extra pages 50€/page.'), 'site-extras'),
              f'<b class="big">350€</b><span class="s">{t("300€ + 50€, πριν από την προαιρετική υποστήριξη.", "€300 + €50, before optional support.")}</span>{cta}']),
            (SHOP_N, t('Για επιχειρήσεις και δημιουργούς που θέλουν να αποκτήσουν ένα επαγγελματικό ηλεκτρονικό κατάστημα, με χαμηλό αρχικό κόστος, πλήρη ιδιοκτησία και αυτονομία στη διαχείριση.', 'For businesses and creators who want a professional online store with a low upfront cost, full ownership and independent management.')
              + '<span class="adv">' + ''.join(f'<span class="tag2">{x}</span>' for x in (t('Πλήρης ιδιοκτησία', 'Full ownership'), t('Αυτόνομη διαχείριση', 'Independent management'), t('Δωρεάν εκπαίδευση', 'Free training'), t('Χωρίς υποχρεωτική συνδρομή στο studio', 'No mandatory studio subscription'), t('Προαιρετική τεχνική υποστήριξη', 'Optional technical support'))) + '</span>',
             [f'<b>300€</b> {t("κατασκευή &amp; εγκατάσταση", "build &amp; setup")}',
              f'<b>{t("Χωρίς υποχρεωτική συνδρομή", "No mandatory subscription")}</b> {t("στο studio", "to the studio")}'
              f'<span class="pnote"><span class="sub">{t("Συνδρομή Shopify", "Shopify subscription")}</span>{t("Η συνδρομή Shopify καταβάλλεται απευθείας στην πλατφόρμα από τον ιδιοκτήτη του ηλεκτρονικού καταστήματος και δεν περιλαμβάνεται στο κόστος κατασκευής ή στην προαιρετική τεχνική υποστήριξη.", "The Shopify subscription is paid by the store owner directly to the platform and is not included in the build cost or in the optional technical support.")}'
              f'<span class="s">{t("Τυχόν έξοδα domain, προμήθειες συναλλαγών, χρεώσεις μεταφορικών, εφαρμογές ή υπηρεσίες τρίτων παρόχων δεν περιλαμβάνονται.", "Any domain costs, transaction fees, shipping charges, apps or third-party services are not included.")}</span></span>',
              ft(t('Δημιουργία και πλήρης παραμετροποίηση e-shop στο Shopify', 'Building and fully configuring your e-shop on Shopify'), t('Επαγγελματικός σχεδιασμός ηλεκτρονικού καταστήματος', 'Professional online store design'), t('Βελτιστοποίηση για κινητά και tablets', 'Optimised for phones and tablets'),
                 t('Ρύθμιση τρόπων πληρωμής και αποστολής', 'Payment and shipping setup'), t('Βασική βελτιστοποίηση SEO', 'Basic SEO optimisation'), t('Καταχώρηση έως 5 ενδεικτικών προϊόντων', 'Listing of up to 5 sample products'), t('Δημιουργία και οργάνωση κατηγοριών προϊόντων', 'Creating and organising product categories'),
                 t('Εγκατάσταση και βασική παραμετροποίηση συμβατών διασυνδέσεων', 'Installing and setting up compatible integrations'), t('Εκπαίδευση στη διαχείριση του e-shop και βίντεο οδηγιών', 'Training in managing your e-shop, with video tutorials'),
                 t('Πλήρης μεταβίβαση ιδιοκτησίας στον πελάτη', 'Full transfer of ownership to you'), t('30 ημέρες δωρεάν τεχνικής υποστήριξης μετά την έναρξη λειτουργίας', '30 days of free technical support after launch')).replace('"ft"', '"ft sm"')
              + f'<span class="pnote"><span class="sub">{t("Το e-shop σας, υπό τον δικό σας έλεγχο.", "Your e-shop, under your control.")}</span>{t("Μετά την παράδοση και την ολοκλήρωση της εκπαίδευσης, μπορείτε να προσθέτετε προϊόντα, να αλλάζετε τιμές, να διαχειρίζεστε παραγγελίες, αποθέματα και προσφορές αυτόνομα, χωρίς να εξαρτάστε από εμάς.", "After handover and training, you can add products, change prices and manage orders, stock and discounts on your own, without depending on us.")}</span>',
              summary('30€', 'Technical Support &amp; Care', t('Και εφάπαξ αναβαθμίσεις από 100€: SEO, κατάλογος προϊόντων, custom λειτουργίες.', 'Plus one-time upgrades from 100€: SEO, product catalog, custom features.'), 'eshop-extras'),
              f'<b class="big">300€</b><span class="s">{t("Χωρίς υποχρεωτική μηνιαία χρέωση στο studio. Η συνδρομή Shopify πληρώνεται χωριστά, απευθείας στο Shopify.", "No mandatory monthly fee to the studio. The Shopify subscription is paid separately, directly to Shopify.")}</span>{cta}']),
            (t('Custom λύσεις', 'Custom website solutions'), t('Πιο σύνθετες ιστοσελίδες, πέρα από τις 3 σελίδες του βασικού πακέτου.', 'More complex websites, beyond the 3 pages of the basic package.'),
             [f'<b>{t("Με προσφορά", "Quoted")}</b>', '—',
              ft(t('Τιμή ανάλογα με την πολυπλοκότητα', 'Priced by complexity'), t('Ξεκάθαρη προσφορά πριν ξεκινήσουμε', 'A clear quote before we start')),
              '—',
              f'<b class="big">{t("Με προσφορά", "Quoted")}</b><span class="s">{t("Στείλε μας τι χρειάζεσαι και απαντάμε με τιμή.", "Tell us what you need and we reply with a price.")}</span>']),
        ]
        cols = ''.join(f'<article class="plan rv{" d" + str(i) if i else ""}"><h3>{n}</h3><p class="who">{w}</p><dl>' + ''.join(f'<div><dt>{r}</dt><dd>{v}</dd></div>' for r, v in zip(rows, vals)) + '</dl></article>' for i, (n, w, vals) in enumerate(P))
        extra = xtra('site-extras', SITE_N, sup_w, upg_w) + xtra('eshop-extras', SHOP_N, sup_e, upg_e)
        out = f'<div class="plans">{cols}</div>{extra}'
        return re.sub(r'(\d[\d–]*)€', r'€\1', out) if s.l == 'en' else out   # English writes €300, Greek 300€
    def work(s, i, key):
        """One project in Selected Work; the two ENUMA ELISH concepts follow one another."""
        return f'<article class="work" id="work-{key}">{s.card(i, key)}</article>'
    def card(s, i, key):
        """A project's large framed preview that opens the live demo, then one meta row."""
        t = s.t; c = CASES[key]; case = s.case(key)
        pv = s.frame(f'<a class="lnk" href="{c['live']}" target="_blank" rel="noopener" aria-label="{c["name"]}: {t("δες το live", "view live")}">' + s.browser(key + '-d.webp', 'athensdigitalframe.vercel.app' + c['live'].rstrip('/'), t(*c['alt'])) + '</a>', 'pv-' + key)
        return f'''<div class="pv rv">{pv}{s.phone(key + '-m.webp', c['name'] + ' ' + t('σε κινητό', 'on a phone'))}</div>
<div class="work-meta rv d1"><span class="n">{i + 1:02d}</span><div class="work-t"><h3>{c['name']}</h3><p class="k">{esc(t(*c['sector']))}</p></div>
<p class="work-d"><span class="chip">{t('Self-initiated concept · φανταστική εταιρεία', 'Self-initiated concept · fictional company')}</span>{esc(t(*c['lead']))}</p>
<div class="btns"><a class="btn tl" href="{case}">{t('Διάβασε το case study', 'Read the case study')} {ARROW}</a><a class="btn tl" href="{c['live']}" target="_blank" rel="noopener">{t('Δες το live', 'View live')} {ARROW_X}</a></div></div>'''
    def case(s, key): return f'{s.pre}/work/{key}.html'
    def navcube(s):
        """Small cube docked bottom-right on wide screens once the hero is gone: it turns to the section being read, a click on a
        face goes there, and a concept face opens its demo. Two concepts share each project face and swap as you scroll. The header menu is the accessible navigation, so this is hidden.
        Faces follow a path of neighbours on the cube (4,0,1,5,3,2), so each step down the page is a quarter turn."""
        t = s.t; out = ''
        rows = [('services', '02', t('Υπηρεσίες', 'Services')), ('tefraon', 'enuma', 'arclines'), ('olivane', 'last-train'), ('process', '04', t('Διαδικασία', 'Process')),
                ('pricing', '05', t('Τιμές', 'Pricing')), ('contact', '08', t('Επικοινωνία', 'Contact'))]
        for f, r in zip((4, 0, 1, 5, 3, 2), rows):
            if r[0] in CASES:                                    # a project face: two concepts take turns on it
              for n, k in enumerate(r):
                c = CASES[k]
                out += f'<a class="nq-f nq-p" data-f="{f}" data-pj="{k}" href="{c["live"]}" tabindex="-1"{" hidden" if n else ""}><img src="/assets/{k}-d.webp" alt="" loading="lazy" decoding="async"><b>Concept</b><span>{c["name"]}</span></a>'
            else:
                out += f'<a class="nq-f" data-f="{f}" href="#{r[0]}" tabindex="-1"><b>{r[1]}</b><span>{r[2]}</span></a>'
        return f'<div class="nq" id="navcube" aria-hidden="true"><div class="nq-c">{out}</div></div>\n'
    def build_case(s, key):
        t = s.t; c = CASES[key]; p = lambda x: esc(t(*x)); o = CASES[c['other']]
        img = key  # assets/<key>-d.webp and -m.webp
        url = f'/work/{key}.html'
        ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": c['name'], "url": SITE + s.case(key), "inLanguage": s.l,
              "description": t(*c['lead']), "creator": {"@id": SITE + "/#org"}}
        out = s.head(f"{c['name']} | {t('Concept project', 'Concept project')} | Athens Digital Frame", t(*c['lead']), url, '/en' + url, c['og'], ld)
        out += s.header(path=url)
        chip = f'<span class="chip">{t("Self-initiated concept · φανταστική εταιρεία", "Self-initiated concept · fictional company")}</span>'
        stages = ''.join(f'<figure><picture>{f"<source srcset={chr(34)}{n}.avif{chr(34)} type={chr(34)}image/avif{chr(34)}>" if avif else ""}<img src="{n}.webp" width="1170" height="653" alt="{p(a)}" loading="lazy" decoding="async"></picture><figcaption>{i + 1:02d}</figcaption></figure>' for i, (n, avif, a) in enumerate(c['stages']))
        out += f'''<section class="phero dark"><div class="wrap">{chip}<p class="eyebrow">{p(c['sector'])}</p>
<h1 class="h1" style="max-width:14ch;font-size:clamp(38px,5vw + 14px,76px)">{c['name']}</h1>
<p class="lead" style="max-width:46ch">{p(c['lead'])}</p>
<div class="btns" style="margin-top:32px"><a class="btn gold" href="{c['live']}" target="_blank" rel="noopener">{t('Δες το live', 'View live')} {ARROW_X}</a><a class="btn" href="{s.home('#contact')}">{t('Ζήτησε δωρεάν demo', 'Request a free demo')} {ARROW}</a></div></div></section>
<section class="sec paper"><div class="wrap"><div class="pv cs-pv rv">{s.frame(s.browser(img + '-d.webp', 'athensdigitalframe.vercel.app' + c['live'].rstrip('/'), t(*c['alt']), eager=True), 'pv-' + key)}<div class="phone"><img src="/assets/{img}-m.webp" width="390" height="844" alt="{c['name']} {t('σε κινητό', 'on a phone')}" loading="lazy" decoding="async"></div></div></div></section>
<section class="sec" aria-labelledby="cs1"><div class="wrap about">
<div class="rv"><p class="eyebrow">01 — Brief</p><h2 class="h2" id="cs1">{t('Το brief που θέσαμε.', 'The brief we set.')}</h2></div>
<div class="txt rv d1">{''.join(f'<p>{p(x)}</p>' for x in c['brief'])}
<ul class="facts" style="margin-top:32px"><li><b>{t('Είδος', 'Type')}</b><span>{t('Concept project με δική μας πρωτοβουλία', 'Self-initiated concept project')}</span></li><li><b>{t('Πελάτης', 'Client')}</b><span>{t('Κανένας· φανταστική εταιρεία', 'None; fictional company')}</span></li><li><b>{t('Αντικείμενο', 'Scope')}</b><span>{t('Σχεδιασμός και κατασκευή', 'Design and build')}</span></li><li><b>Live</b><span><a href="{c['live']}" target="_blank" rel="noopener">athensdigitalframe.vercel.app{c['live'].rstrip('/')}</a></span></li></ul></div>
</div></section>
<section class="sec paper" aria-labelledby="cs2"><div class="wrap"><div class="about">
<div class="rv"><p class="eyebrow">02 — {t('Κατεύθυνση', 'Direction')}</p><h2 class="h2" id="cs2">{t('Σχεδιαστική κατεύθυνση.', 'Design direction.')}</h2></div>
<div class="txt rv d1">{''.join(f'<p>{p(x)}</p>' for x in c['direction'])}
<ul class="sw" aria-label="{t('Χρώματα', 'Colours')}">{''.join(f'<li><i style="background:{h}"></i>{h.upper()}</li>' for h in c['palette'])}</ul>
<ul class="facts">{''.join(f'<li><b>{esc(n)}</b><span>{p(r)}</span></li>' for n, r in c['fonts'])}</ul></div></div>
{f'<div class="stages rv">{stages}</div>' if stages else ''}</div></section>
<section class="sec" aria-labelledby="cs3"><div class="wrap">
<div class="sechead rv"><div><p class="eyebrow">03 — {t('Στοιχεία', 'Components')}</p><h2 class="h2" id="cs3">{t('Τι περιέχει.', 'What it contains.')}</h2></div></div>
<ol class="caps">{''.join(f'<li class="rv"><span class="n">{i + 1:02d}</span><h3>{p(h)}</h3><p>{p(x)}</p></li>' for i, (h, x) in enumerate(c['parts']))}</ol>
</div></section>
<section class="sec paper" aria-labelledby="cs4"><div class="wrap about">
<div class="rv"><p class="eyebrow">04 — {t('Συμπεριφορά', 'Behaviour')}</p><h2 class="h2" id="cs4">{t('Κινητό και κίνηση.', 'Phone and motion.')}</h2></div>
<div class="txt rv d1"><ul class="facts"><li><b>Responsive</b><span>{p(c['responsive'])}</span></li><li><b>{t('Κίνηση', 'Motion')}</b><span>{p(c['motion'])}</span></li><li><b>{t('Δείγματα', 'Samples')}</b><span>{p(c['sample'])}</span></li></ul></div>
</div></section>
<section class="sec dark" aria-labelledby="cs5"><div class="wrap about">
<div class="rv"><p class="eyebrow">05 — {t('Επόμενο βήμα', 'Next step')}</p><h2 class="h2" id="cs5">{t('Δες πώς θα φαινόταν το δικό σου site.', 'See how your own site would look.')}</h2></div>
<div class="txt rv d1"><p>{t('Το δωρεάν demo έρχεται πριν από οποιαδήποτε πληρωμή. Δεν σου αρέσει; Δεν πληρώνεις τίποτα.', 'The free demo comes before any payment. Do not like it? You pay nothing.')}</p>
<div class="btns" style="margin-top:24px"><a class="btn gold" href="{s.home('#contact')}">{t('Ζήτησε δωρεάν demo', 'Request a free demo')} {ARROW}</a><a class="btn" href="{s.case(c['other'])}">{t('Επόμενο concept', 'Next concept')}: {o['name']} {ARROW}</a></div></div>
</div></section>
'''
        out += s.footer()
        return out

    def build_privacy(s):
        """Every statement here describes what the site actually does; change the code first, then this text."""
        t = s.t; url = '/privacy.html'
        parts = [
            (t('Ποιοι είμαστε', 'Who we are'), t(f'Η Athens Digital Frame είναι ένα μικρό ψηφιακό στούντιο στην Αθήνα. Για οτιδήποτε αφορά τα δεδομένα σου, γράψε μας στο <a href="mailto:{MAIL}">{MAIL}</a>.', f'Athens Digital Frame is a small digital studio in Athens, Greece. For anything about your data, write to <a href="mailto:{MAIL}">{MAIL}</a>.')),
            (t('Η φόρμα επικοινωνίας', 'The contact form'), t('Η φόρμα δεν στέλνει τίποτα σε εμάς ή σε κάποιον server. Όταν πατάς το κουμπί, ανοίγει η εφαρμογή email σου με έτοιμο μήνυμα. Το λαμβάνουμε μόνο αν πατήσεις αποστολή εκεί. Από εκείνο το σημείο, το μήνυμα το διαχειρίζεται ο πάροχος email σου με τους δικούς του όρους.', 'The form does not send anything to us or to a server. When you press the button, it opens your email app with a prepared message. We receive it only if you press send there. From that point the message is handled by your email provider under their own terms.')),
            (t('Τα μηνύματα που μας στέλνεις', 'Messages you send us'), t('Αν επικοινωνήσεις μαζί μας με Instagram, τηλέφωνο ή email, χρησιμοποιούμε όσα μας γράφεις μόνο για να σου απαντήσουμε και να ετοιμάσουμε το demo ή το project σου. Δεν τα πουλάμε και δεν τα δίνουμε σε τρίτους για διαφήμιση.', 'If you contact us by Instagram, phone or email, we use what you tell us only to reply and to prepare your demo or project. We do not sell it or pass it to anyone for advertising.')),
            (t('Φιλοξενία', 'Hosting'), t('Το site φιλοξενείται στη Vercel. Όπως κάθε πάροχος φιλοξενίας, επεξεργάζεται τεχνικά δεδομένα του αιτήματος, όπως τη διεύθυνση IP σου, για να σου παραδώσει τις σελίδες.', 'The site is hosted by Vercel. Like any web host, it processes technical request data such as your IP address in order to deliver the pages.')),
            ('Cookies', t('Το site δεν τοποθετεί cookies, γι’ αυτό δεν υπάρχει banner για cookies.', 'This site does not set cookies, which is why there is no cookie banner.')),
            (t('Τα concept demos', 'The concept demos'), t('Τα τρία concept sites (Olivane Estate, Arclines Freight, ENUMA ELISH) φορτώνουν τις γραμματοσειρές τους από το Google Fonts, οπότε ο browser σου συνδέεται με την Google όταν τα ανοίγεις. Οι φόρμες τους είναι επιδείξεις και δεν στέλνουν τίποτα. Το καλάθι του ENUMA ELISH αποθηκεύεται μόνο στον browser σου (local storage) και δεν αποστέλλεται πουθενά.', 'The three concept sites (Olivane Estate, Arclines Freight, ENUMA ELISH) load their fonts from Google Fonts, so your browser connects to Google when you open them. Their forms are demonstrations and send nothing. The ENUMA ELISH bag is kept only in your browser (local storage) and is never sent anywhere.')),
            (t('Τα δικαιώματά σου', 'Your rights'), t('Με βάση τον GDPR μπορείς να ρωτήσεις ποια δεδομένα σου έχουμε και να ζητήσεις να τα διορθώσουμε ή να τα διαγράψουμε. Γράψε μας στο παραπάνω email. Μπορείς επίσης να απευθυνθείς στην Αρχή Προστασίας Δεδομένων Προσωπικού Χαρακτήρα (<a href="https://www.dpa.gr" target="_blank" rel="noopener">dpa.gr</a>).', 'Under the GDPR you can ask what data we hold about you and ask us to correct or delete it. Write to the email above. You can also complain to the Hellenic Data Protection Authority (<a href="https://www.dpa.gr" target="_blank" rel="noopener">dpa.gr</a>).')),
        ]
        title = t('Πολιτική απορρήτου', 'Privacy policy')
        ld = {"@context": "https://schema.org", "@type": "WebPage", "name": f'{title} | Athens Digital Frame', "url": SITE + s.pre + url, "inLanguage": s.l, "isPartOf": {"@id": SITE + "/#org"}}
        out = s.head(f'{title} | Athens Digital Frame', t('Τι δεδομένα επεξεργάζεται το site της Athens Digital Frame: χωρίς cookies, χωρίς λογαριασμούς, η φόρμα δεν αποθηκεύει τίποτα.', 'What data the Athens Digital Frame site processes: no cookies, no accounts, and the form stores nothing.'), url, '/en' + url, 'og-v5.jpg' if s.l == 'el' else 'og-en-v3.jpg', ld)
        out += s.header(path=url)
        out += f'''<section class="phero dark"><div class="wrap"><p class="eyebrow">{t('Νομικά', 'Legal')}</p>
<h1 class="h1" style="max-width:14ch;font-size:clamp(38px,5vw + 14px,76px)">{title}</h1>
<p class="lead" style="max-width:46ch">{t('Με λίγα λόγια: το site δεν τοποθετεί cookies, δεν έχει λογαριασμούς και δεν αποθηκεύει όσα γράφεις.', 'In short: this site sets no cookies, has no accounts and does not store what you type.')}</p></div></section>
<section class="sec"><div class="wrap about"><div><p class="eyebrow">{t('Τελευταία ενημέρωση', 'Last updated')}</p><p class="h2" style="font-size:var(--fs-2)">{t('11 Νοεμβρίου 2026', '11 November 2026')}</p></div>
<div class="txt legal">{''.join(f'<h2>{h}</h2><p>{x}</p>' for h, x in parts)}</div></div></section>
'''
        out += s.footer()
        return out

    def build_industries(s):
        """Offers by industry, copy from the owner (EN) with Greek translation. Prices are added later, with the owner."""
        t = s.t; url = '/industries.html'; p = lambda x: esc(t(*x))
        title = t('Λύσεις ανά κλάδο', 'Services by industry')
        ld = {"@context": "https://schema.org", "@type": "WebPage", "name": f'{title} | Athens Digital Frame', "url": SITE + s.pre + url, "inLanguage": s.l, "isPartOf": {"@id": SITE + "/#org"},
              "mainEntity": {"@type": "OfferCatalog", "name": title, "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": t(*offer), "audience": {"@type": "BusinessAudience", "name": t(*name)},
                  "description": '; '.join(t(*f) for f in feats), "provider": {"@id": SITE + "/#org"}}} for name, offer, feats in INDUSTRIES]}}
        out = s.head(f'{title} | Athens Digital Frame', t('Ιστοσελίδες, κρατήσεις και αυτοματισμοί για 15 κλάδους: κομμωτήρια, οδοντιατρεία, studios, ξενοδοχεία, μεσιτικά, boutiques και άλλους.', 'Websites, booking and automation for 15 industries: salons, dental clinics, studios, hotels, real estate, boutiques and more.'),
                     url, '/en' + url, 'og-v5.jpg' if s.l == 'el' else 'og-en-v3.jpg', ld)
        out += s.header('industries', url)
        ico = lambda i: f'<svg class="ind-i" viewBox="0 0 24 24" aria-hidden="true">{IND_ICONS[i]}</svg>'
        slug = lambda name: re.sub(r'[^a-z]+', '-', name[1].lower()).strip('-')   # English slug on both languages, so a shared link works on either
        def go(i, name, offer):   # demo button (fills the form below via site.js; without JS it just jumps there) and the link to the next industry
            nxt = INDUSTRIES[(i + 1) % len(INDUSTRIES)][0]
            pre = esc(f"{t('Κλάδος', 'Industry')}: {t(*name)}. {t('Ενδιαφέρομαι για', 'Interested in')}: {t(*offer)}.")
            return (f'<div class="ind-go"><a class="btn" href="#contact" data-ind="{pre}" data-cat="{IND_CATS[i]}">{t("Ζήτησε demo για τον κλάδο σου", "Request a demo for your business")} {ARROW}</a>'
                    f'<a class="ind-nx" href="#{slug(nxt)}">{t("Επόμενος κλάδος", "Next industry")}: {p(nxt)} <span aria-hidden="true">→</span></a></div>')
        items = ''.join(f'<li class="rv" id="{slug(name)}"><span class="n">{i + 1:02d}{ico(i)}</span><h3>{p(name)}</h3><div><p><b>{t("Προτεινόμενη λύση", "Suggested offer")}:</b> {p(offer)}</p><ul class="ft">{"".join(f"<li>{p(f)}</li>" for f in feats)}</ul>{go(i, name, offer)}</div></li>'
                        for i, (name, offer, feats) in enumerate(INDUSTRIES))
        index = ''.join(f'<li><a href="#{slug(name)}"><span>{i + 1:02d}</span>{ico(i)}{p(name)}</a></li>' for i, (name, _, _) in enumerate(INDUSTRIES))
        out += f'''<section class="phero dark"><div class="wrap ind-hero"><div><p class="eyebrow">{t('Κλάδοι', 'Industries')}</p>
<h1 class="h1" style="max-width:14ch;font-size:clamp(38px,5vw + 14px,76px)">{t('Λύσεις <em>ανά κλάδο.</em>', 'Services <em>by industry.</em>')}</h1>
<p class="lead" style="max-width:46ch">{t('Ιστοσελίδα, κρατήσεις και αυτοματισμοί, προσαρμοσμένα στον τρόπο που δουλεύει ο κλάδος σου.', 'A website, bookings and automation, shaped around the way your industry works.')}</p></div>
<nav class="ind-ix" aria-label="{t('Οι κλάδοι', 'All industries')}"><ol>{index}</ol></nav></div></section>
<section class="sec"><div class="wrap"><ol class="caps ind">{items}</ol>
<div class="pcard rv" style="background:transparent;margin-top:clamp(40px,5vw,72px)"><span class="eyebrow">{t('Άλλος κλάδος', 'Other industries')}</span><h3 style="margin-top:12px">{t('Δεν βλέπεις τον κλάδο σου;', 'Not on the list?')}</h3>
<p class="d">{t('Φτιάχνουμε ιστοσελίδες, e-shops και αυτοματισμούς για κάθε είδους επιχείρηση. Πες μας τι κάνεις και σου προτείνουμε τι ταιριάζει.', 'We build websites, e-shops and automation for every kind of business. Tell us what you do and we suggest what fits.')}</p>
<div class="btns" style="margin-top:24px"><a class="btn gold" href="#contact">{t('Ζήτησε δωρεάν demo', 'Request a free demo')} {ARROW}</a><a class="btn" href="{s.prices()}">{t('Δες τις τιμές', 'See pricing')} {ARROW}</a></div></div></div></section>
{s.steps3('sec paper')}
{s.guarantee()}
'''
        out += s.footer()
        return out

    def build_404(s):
        """Vercel serves /404.html for every unknown path, Greek or English, so the page carries both languages."""
        t = s.t; H = s.home
        ld = {"@context": "https://schema.org", "@type": "WebPage", "name": 'Page not found | Athens Digital Frame', "isPartOf": {"@id": SITE + "/#org"}}
        out = s.head('Η σελίδα δεν βρέθηκε | Page not found | Athens Digital Frame', 'Η σελίδα δεν υπάρχει. The page does not exist.', '/', '/en/', 'og-v5.jpg', ld, noindex=True)
        out += s.header()
        out += f'''<section class="phero dark"><div class="wrap"><p class="eyebrow">404</p>
<h1 class="h1" style="max-width:14ch;font-size:clamp(38px,5vw + 14px,76px)">Η σελίδα <em>δεν βρέθηκε.</em></h1>
<p class="lead" style="max-width:46ch">Ίσως άλλαξε διεύθυνση ή γράφτηκε λάθος. Ξεκίνα από την αρχική ή δες τα projects.</p>
<p class="lead" style="max-width:46ch;margin-top:16px;color:var(--muted)" lang="en">Page not found. The address may have changed or been mistyped.</p>
<div class="btns" style="margin-top:32px"><a class="btn gold" href="{H()}">Αρχική σελίδα {ARROW}</a><a class="btn" href="{H('#projects')}">Projects {ARROW}</a><a class="btn" href="/en/" lang="en">English site {ARROW}</a></div></div></section>
'''
        out += s.footer()
        return out

    def steps3(s, cls='sec'):
        t = s.t
        return f'''<section class="{cls}" id="process"><div class="wrap"><div class="sechead"><div><p class="eyebrow">{t('Διαδικασία','Process')}</p><h2 class="h2">{t('Πώς δουλεύουμε','How we work')}</h2></div></div>
<ol class="three"><li><span class="n">1</span><h3>{t('Στέλνεις μήνυμα','You message us')}</h3><p>{t('Μας λες τι δουλειά κάνεις και τι χρειάζεσαι.','Tell us what you do and what you need.')}</p></li><li><span class="n">2</span><h3>{t('Δωρεάν demo','Free demo')}</h3><p>{t('Φτιάχνουμε ένα demo για την επιχείρησή σου.','We build a demo for your business.')}</p></li><li><span class="n">3</span><h3>{t('Live σε 3–5 ημέρες','Live in 3–5 days')}</h3><p>{t('Αν σου αρέσει, ανεβαίνει και είναι έτοιμο.','If you like it, it goes live and it is ready.')}</p></li></ol></div></section>'''
    def guarantee(s):
        t = s.t
        return f'''<section class="sec dark" id="contact"><div class="wrap contact"><div><p class="eyebrow">{t('Εγγύηση','Guarantee')}</p><h2 class="h2" style="max-width:14ch">{t('Δεν σου αρέσει το demo; <em>Δεν πληρώνεις τίποτα.</em>','Do not like the demo? <em>You pay nothing.</em>')}</h2><p class="lead" style="margin-top:20px">{t('Θες να δεις πώς θα φαίνεται η δική σου; Στείλε μας μήνυμα και φτιάχνουμε δωρεάν demo.','Want to see how yours would look? Message us and we build a free demo.')}</p>
<div class="ways"><a href="{DM}" target="_blank" rel="noopener"><span>Instagram DM</span><span>@athens.digitalframe</span></a><a href="mailto:{MAIL}"><span>Email</span><span>{MAIL}</span></a></div></div>
<div>{s.form()}</div></div></section>'''

    def build_prices(s):
        t = s.t
        ld = {"@context": "https://schema.org", "@type": "WebPage", "name": t('Τιμές | Athens Digital Frame', 'Pricing | Athens Digital Frame'), "url": SITE + s.prices(), "inLanguage": s.l,
              "isPartOf": {"@id": SITE + "/#org"}}
        out = s.head(t('Τιμές ιστοσελίδων & e-shop | Athens Digital Frame', 'Website & e-shop pricing | Athens Digital Frame'),
                     t('Ιστοσελίδα 300€ για έως 3 σελίδες, hosting & domain 50€/έτος. E-shop στο Shopify με εγκατάσταση 300€, χωρίς υποχρεωτική συνδρομή στο studio· προαιρετική υποστήριξη 30€/μήνα. Χωρίς ΦΠΑ.', 'Website €300 for up to 3 pages, hosting & domain €50/year. Shopify e-shop with €300 setup and no mandatory studio subscription; optional support €30/month. No VAT.'),
                     '/prices.html', '/en/prices.html', 'og-v5.jpg' if s.l == 'el' else 'og-en-v3.jpg', ld)
        out += s.header('prices')
        out += f'''<section class="phero dark"><div class="wrap"><p class="eyebrow">{t('Τιμές','Pricing')}</p><h1 class="h1" style="max-width:14ch;font-size:clamp(38px,5vw+14px,76px)">{t('Ξεκάθαρες τιμές, <em>τίποτα κρυφό.</em>','Clear prices, <em>nothing hidden.</em>')}</h1>
<p class="lead">{t('Εφάπαξ, επαναλαμβανόμενα, υποχρεωτικά και προαιρετικά κόστη, γραμμένα ξεχωριστά. Οι τιμές δεν υπόκεινται σε ΦΠΑ.','One-time, recurring, mandatory and optional costs, written apart. Prices are not subject to VAT.')}</p></div></section>
<section class="sec"><div class="wrap">
{s.plans()}
<p class="vat">{t('Οι τιμές δεν υπόκεινται σε ΦΠΑ.','Prices are not subject to VAT.')}</p></div></section>
<section class="sec paper"><div class="wrap"><div class="pcard" style="background:transparent;margin-top:clamp(20px,3vw,40px)"><span class="eyebrow">{t('Συστάσεις','Referrals')}</span><h3 style="margin-top:12px">{t('Πρόγραμμα συστάσεων','Referral programme')}</h3><p class="d">{t('Συστήνεις μια επιχείρηση και κερδίζεις 50€ μετρητά ή 2 μήνες δωρεάν συντήρηση. Ο φίλος σου παίρνει 10% έκπτωση.','Refer a business and earn €50 cash or 2 months of free maintenance. Your friend gets 10% off.')}</p></div></div></section>
{s.steps3()}
<section class="sec paper"><div class="wrap incl"><div><p class="eyebrow">{t('Περιλαμβάνεται','Included')}</p><h2 class="h2" style="max-width:none">{t('Τι περιλαμβάνεται','What is included')}</h2>
<div class="incl" style="margin-top:32px"><div><h3 style="font-size:var(--fs-2)">{t('Ιστοσελίδα','Website')}</h3><ul class="ft"><li>Hosting &amp; domain</li><li>{t('Έως 3 σελίδες','Up to 3 pages')}</li><li>{t('Φόρμα επικοινωνίας','Contact form')}</li><li>Google Maps</li><li>{t('Βασικό τοπικό SEO','Local SEO basics')}</li></ul></div>
<div><h3 style="font-size:var(--fs-2)">E-shop</h3><ul class="ft"><li>{t('Πληρωμές με κάρτα','Card payments')}</li><li>{t('Αποστολές & αντικαταβολή','Shipping & cash on delivery')}</li><li>{t('Διαχείριση από κινητό','Manage from your phone')}</li><li>{t('Πλήρης ιδιοκτησία του e-shop','Full ownership of your e-shop')}</li><li>{t('Εκπαίδευση και βίντεο οδηγιών','Training and video tutorials')}</li></ul></div></div></div>
<div><p class="eyebrow">{t('Από εσένα','From you')}</p><h2 class="h2" style="max-width:none">{t('Τι χρειάζομαι από σένα','What we need from you')}</h2><p class="lead" style="margin-top:20px">{t('Το λογότυπό σου και μερικές φωτογραφίες, αν έχεις. Για τα κείμενα μην ανησυχείς, τα γράφουμε εμείς.','Your logo and a few photos, if you have them. Do not worry about the copy, we write it.')}</p></div></div></section>
{s.guarantee()}
'''
        out += s.footer()
        return out

def w(path, txt):
    p = os.path.join(ROOT, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8', newline='\n').write(txt); print('wrote', path, len(txt))
if __name__ == '__main__':
    for lang in ('el', 'en'):
        p = Page(lang); pre = 'en/' if lang == 'en' else ''
        w(pre + 'index.html', p.build_home()); w(pre + 'prices.html', p.build_prices())
        for k in CASES: w(pre + f'work/{k}.html', p.build_case(k))
        w(pre + 'privacy.html', p.build_privacy()); w(pre + 'industries.html', p.build_industries())
    w('404.html', Page('el').build_404())
    # sitemap from the same list of pages, so a new page cannot be forgotten
    pages = ['/', '/prices.html', '/industries.html', '/privacy.html'] + [f'/work/{k}.html' for k in CASES]
    alt = lambda u: f'\n    <xhtml:link rel="alternate" hreflang="el" href="{SITE}{u}"/>\n    <xhtml:link rel="alternate" hreflang="en" href="{SITE}/en{u}"/>'
    w('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
      + ''.join(f'  <url><loc>{SITE}{l}{u}</loc>{alt(u)}</url>\n' for u in pages for l in ('', '/en')) + '</urlset>\n')
