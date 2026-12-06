from html import escape
from pathlib import Path
import json
import os

from service_content import SERVICES

ROOT = Path(__file__).with_name("rosh-site")
BASE = os.environ.get("SITE_URL", "https://roshwork.vercel.app").rstrip("/")
PREVIEW = os.environ.get("INDEX_SITE") != "1"
NAME = "Rosh Workforce Services Ltd"
EMAIL = "info@roshworkforceservices.co.uk"
TEL = "07448 474587"
PHONE = "+447448474587"
ADDRESS = "350 Staines Road, Feltham, England, TW14 8DA"
CH = "https://find-and-update.company-information.service.gov.uk/company/17588330"
MAP = "https://www.google.com/maps/search/?api=1&amp;query=350+Staines+Road+Feltham+TW14+8DA"
ASSETS = ROOT / "assets"
IMAGES = json.loads((ASSETS / "photos.json").read_text(encoding="utf-8"))
pages = {}

def photo(name, eager=False, sizes="(max-width: 700px) calc(100vw - 36px), (max-width: 1100px) 48vw, 670px", mobile=False):
    asset = IMAGES[name]
    def srcset(entries):
        return ", ".join(f'/assets/{item["file"]} {item["width"]}w' for item in entries)
    largest = asset["variants"][-1]
    attrs = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    img = f'<img src="/assets/{largest["file"]}" width="{largest["width"]}" height="{largest["height"]}" srcset="{srcset(asset["variants"])}" sizes="{sizes}" {attrs} alt="{escape(asset["alt"])}">'
    if mobile:
        return f'<picture><source media="(max-width: 700px)" srcset="{srcset(asset["mobile"])}" sizes="100vw">{img}</picture>'
    return img

def button(label, href, secondary=False):
    style = "btn secondary" if secondary else "btn"
    return f'<a class="{style}" href="{href}">{label}<span aria-hidden="true">↗</span></a>'

def eyebrow(label):
    return f'<span class="eyebrow">{label}</span>' if label else ""

def brand():
    return '<a class="brand" href="/" aria-label="Rosh Workforce Services home"><img src="/assets/logo.svg" width="44" height="44" alt=""><span>ROSH<small>WORKFORCE SERVICES</small></span></a>'

def crumbs(items):
    parts = ['<li><a href="/">Home</a></li>'] + [f'<li><a href="{url}">{label}</a></li>' for label,url in items[:-1]]
    parts.append(f'<li aria-current="page">{items[-1][0]}</li>')
    return '<nav class="wrap crumb" aria-label="Breadcrumb"><ol>'+"".join(parts)+'</ol></nav>'

def mast(label, heading, intro, image=None, action=""):
    image_html = f'<div class="mast-image">{photo(image,True)}</div>' if image else ""
    actions = f'<div class="actions">{action}</div>' if action else ""
    return f'<section class="mast {"has-image" if image else ""}"><div class="wrap mast-grid"><div class="mast-text">{eyebrow(label)}<h1>{heading}</h1><p>{intro}</p>{actions}</div>{image_html}</div></section>'

def lead(label, heading, intro=""):
    return f'<div class="lead"><div>{eyebrow(label)}<h2>{heading}</h2></div>{f"<p>{intro}</p>" if intro else ""}</div>'

def section(label, heading, content, intro="", style="", anchor=""):
    id_attr = f' id="{anchor}"' if anchor else ""
    return f'<section class="section {style}"{id_attr}><div class="wrap">{lead(label,heading,intro)}{content}</div></section>'

def feature(image, label, heading, copy, action="", reverse=False, tone=""):
    return f'''<section class="section feature {tone}"><div class="wrap split {"reverse" if reverse else ""}">
    <div class="feature-image">{photo(image)}</div><div class="feature-copy">{eyebrow(label)}<h2>{heading}</h2><p>{copy}</p>{f"<div class=actions>{action}</div>" if action else ""}</div>
    </div></section>'''

def card(service):
    return f'''<article class="service-card"><a href="/services/{service["slug"]}" aria-label="Explore {service["name"]}">
    {photo(service["slug"],sizes="(max-width: 700px) calc(100vw - 36px), (max-width: 1050px) 31vw, 445px")}
    <div class="card-body"><h3>{service["name"]}</h3><p>{service["short"]}</p><span class="card-action">View service <span aria-hidden="true">↗</span></span></div>
    </a></article>'''

def cards(services=SERVICES):
    return '<div class="grid service-grid">' + ''.join(map(card,services)) + '</div>'

def recap(entries, numbered=False):
    tag = "ol" if numbered else "ul"
    return f'<{tag} class="grid recap {"numbered" if numbered else ""}">' + ''.join(f'<li><h3>{heading}</h3><p>{desc}</p></li>' for heading,desc in entries) + f'</{tag}>'

def faq(rows):
    return '<div class="accordion">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in rows) + '</div>'

def faq_panel(heading, rows, footer="", anchor=""):
    id_attr = f' id="{anchor}"' if anchor else ""
    return f'<section class="section faq-panel"{id_attr}><div class="wrap split"><div><h2>{heading}</h2>{f"<div class=actions>{footer}</div>" if footer else ""}</div>{faq(rows)}</div></section>'

def callout(heading="Talk through what your site needs.",copy="Share your postcode, dates and the work you need to cover.", label="Start an enquiry", href="/contact"):
    return f'<section class="section"><div class="wrap callout"><div><h2>{heading}</h2><p>{copy}</p></div><div class="actions">{button(label,href)}{button("Call "+TEL,"tel:"+PHONE,True)}</div></div></section>'

def page(path, title, description, body, image="hero"):
    pages[path] = (title, description, body, image)

GENERAL = [
    ("Do you cover my postcode?","We’re based in Feltham. Send the site postcode and dates so we can confirm whether your location and timing can be supported."),
    ("Can I discuss more than one service?","Yes. For a combined brief please list each requirement separately and flag where the timings or responsibilities overlap."),
    ("How do I get a price?","We’ll need the site location, dates, hours and duties before a scope and quote can be discussed."),
    ("Where do I send a work enquiry?","Use <a href='/careers'>Careers</a> to tell us what work you’re interested in, where you can travel and when you’re available.")
]
PROCESS = [
    ("Send the brief","Tell us which duties, site and dates are involved. Mention any immediate deadlines."),
    ("Discuss fit and availability","We’ll talk through the practical requirements, coverage and who is responsible for each part."),
    ("Confirm the next step","Check the agreed scope, any applicable requirements and commercial details before work starts.")
]
ENVIRONMENTS = [
    ("office","Commercial offices","Give visitors and contractors a clear arrival point and keep shared routines easy to follow."),
    ("logistics","Warehouses & distribution","Set out headcount, shift timings and site requirements so the work can be scoped accurately."),
    ("workplace","Shared workplaces","Make recurring duties and handovers clear for the different teams using the same building.")
]
def environments():
    content = "".join(f'<article class="environment">{photo(image,sizes="(max-width: 700px) calc(100vw - 36px), 31vw")}<h3>{title}</h3><p>{desc}</p></article>' for image,title,desc in ENVIRONMENTS)
    return section("Workplace scenarios","Support shaped around the site.",f'<div class="grid">{content}</div>',"What needs doing varies by site. Use these scenarios to identify the details to send us.","tint")

def combined():
    return feature("handover","Combined support","Bring related site needs into one brief.","A hiring requirement, an entrance handover and routine duties can land with the same manager. Include each item in one enquiry, then clarify what needs to happen, which teams are involved and where responsibilities meet.",button("Discuss a combined brief","/contact?service=multiple"),True,"dark")

def coverage():
    return feature("coverage","Based in Feltham","Start with your site postcode.","Our registered office is in Feltham, West London. Share your work location, the dates you need and any access restrictions so we can discuss availability for your site.",button("Get in touch","/contact",True))

shortcuts = ''.join(f'<a href="/services/{s["slug"]}">{s["name"]}<span aria-hidden="true">↗</span></a>' for s in SERVICES)
home = f'''
<section class="hero"><div class="wrap hero-grid"><div class="hero-copy">{eyebrow("Workforce & site services · Feltham")}
<h1>Keep your site <em>running.</em></h1><p>Find a clearer way to cover hiring gaps, manage site arrivals and stay on top of everyday facilities work.</p>
<div class="actions">{button("Discuss your requirements","/contact")}{button("Explore services","/services",True)}</div></div>
<div class="hero-image">{photo("hero",True,"(max-width: 700px) 100vw, (max-width: 1000px) 52vw, 790px",True)}</div></div></section>
<div class="shortcuts"><div class="wrap">{shortcuts}</div></div>
'''
home += section("Services","What does your site need?",cards(),"For employers, property teams and site managers dealing with a hiring gap, a busy entrance or routine work that needs an owner.",anchor="services")
home += environments()+combined()
home += section("Getting started","From your first brief to a clear next step.",recap(PROCESS,True))
home += coverage()
home += feature("careers","Careers","Looking for work?","Tell us what work you’re interested in, where you can travel and when you’re available. Start with a brief introduction and your contact details.",button("Go to Careers","/careers",True),True,"tint")
home += faq_panel("Questions before you enquire",GENERAL[:3],button("View all FAQs","/faqs",True))
page("/","Workforce & Site Services in Feltham","Recruitment, private security and facilities support enquiries for employers and site managers. Based in Feltham, West London.",home+callout())

comparison = [
    ("Hiring gaps and upcoming shifts","Recruitment & staffing","Role, headcount, hours, start date and essential experience.","/services/staffing"),
    ("Visitor access and on-site responsibilities","Private security","Site postcode, entrances, hours and proposed security duties.","/services/security"),
    ("Routine tasks and shared spaces","Facilities support","Areas, tasks, frequency, access and current responsibilities.","/services/facilities")
]
table = '<table class="compare"><thead><tr><th scope="col">What needs attention?</th><th scope="col">Service</th><th scope="col">What to include</th></tr></thead><tbody>'
for need, service, supplies, href in comparison:
    table += f'<tr><th scope="row">{need}</th><td><a href="{href}">{service}</a></td><td>{supplies}</td></tr>'
table += '</tbody></table>'
services = mast("Services","Practical support for people and places.","Find the right starting point for hiring, visitors or everyday site work. If your needs overlap, send them in one brief.","handover",button("Compare services","#compare"))
services += crumbs([("Services","")])
services += section("Explore services","Choose the support you need.",cards(),"Use each service page to see which details will help us understand your requirements.")
services += section("Choosing a service","Match the problem to the right enquiry.",table,style="tint",anchor="compare")
services += environments()+combined()
services += section("Getting started","What happens after you get in touch?",recap(PROCESS,True))
services += faq_panel("Planning a service brief",GENERAL[:3],button("See all FAQs","/faqs",True))
page("/services","Recruitment, Private Security & Facilities Services","Explore recruitment, security and facilities support from Rosh Workforce Services Ltd, based in Feltham.",services+callout(),"handover")

for s in SERVICES:
    inquiry = "/contact?service="+s["slug"]
    content = mast(s["name"],s["headline"],s["intro"],s["slug"],button(s["action"],inquiry))
    content += crumbs([("Services","/services"),(s["name"],"")])
    content += section("Common requirements",s["problems_title"],recap(s["problems"]))
    content += feature(s["feature_image"],s["feature_label"],s["feature_title"],s["feature_text"],tone="tint")
    checklist = '<dl class="checklist">'+''.join(f'<div><dt>{label}</dt><dd>{description}</dd></div>' for label,description in s["checklist"])+'</dl>'
    title, description = s["example"]
    content += section("Prepare your enquiry","What to include in your brief.",checklist+f'<aside class="example"><h3>{title}</h3><p>{description}</p></aside>')
    content += faq_panel(s["name"]+" FAQs",s["faqs"])
    content += section("Related services","Other support for your site.",cards([other for other in SERVICES if other is not s]),style="tint")
    page("/services/"+s["slug"],s["title"],s["intro"],content+callout(label=s["action"],href=inquiry),s["slug"])

facts = f'<dl class="checklist"><div><dt>Registered company</dt><dd>{NAME}</dd></div><div><dt>Company number</dt><dd>17588330, England and Wales</dd></div><div><dt>Registered office</dt><dd>{ADDRESS}</dd></div><div><dt>Director</dt><dd>Reuben Rosh Pereira</dd></div></dl><div class="actions">{button("Company record",CH,True)}</div>'
about = mast("About Rosh","A Feltham business focused on site needs.","Rosh Workforce Services Ltd handles enquiries across employment placement, private security and combined facilities support.","coverage",button("Explore our services","/services"))
about += crumbs([("About","")])
about += section("Working with Rosh","Start with the work that needs doing.",recap([("A defined brief","Share what needs covering first, where it happens and who the relevant site contacts are."),("Clear responsibilities","Discuss where existing teams and providers are involved so the scope is clear."),("An informed choice","Agree timing, duties and relevant requirements before committing to work.")]),"A practical brief makes it easier to plan the relationship and make the responsibilities clear from the start.")
about += combined()+section("Company details","Registered in England and Wales.",facts)+callout()
page("/about","About Rosh Workforce Services in Feltham","Learn about Rosh Workforce Services Ltd, its Feltham registered office and its approach to commercial site enquiries.",about,"coverage")

candidate_mail = f"mailto:{EMAIL}?subject=Work%20enquiry"
careers = mast("Careers","Tell us what work you’re looking for.","Send a short introduction with your preferred work, the areas you can travel to and when you’re available.","careers",button("Email a work enquiry",candidate_mail))
careers += crumbs([("Careers","")])
careers += section("First introduction","Make it easy to understand your availability.",recap([("Type of work","Name your preferred role and mention the experience or skills most relevant to it."),("Travel and dates","Include your general area, how far you can travel and the days or shifts you can work."),("How to reply","Include an email address or phone number. Keep identity documents and bank details out of your initial enquiry.")]))
careers += section("Example email","What a first message could look like.",'<div class="example"><p>Hi Rosh team, I’m interested in warehouse work and I’m based in the Feltham area. I have experience preparing orders and can work weekday mornings. I’m available from next week. Please let me know if there are suitable opportunities to discuss.</p></div>',style="tint")
careers += faq_panel("Work enquiry questions",[("Can I apply for a listed role here?","This page is for general enquiries. If there’s a relevant opportunity, we can discuss its details with you."),("Should I send a CV straight away?","Start with a short overview of your experience and availability. If more information is needed, we can discuss how to share it."),("How are my details handled?","Read the <a href='/privacy'>privacy notice</a> for information about initial email enquiries.")])
careers += callout("Send your work enquiry.","Include your preferred role, travel area and availability.","Open an email",candidate_mail)
page("/careers","Work Enquiries in Feltham","Tell Rosh what work you’re looking for, where you can travel and when you’re available.",careers,"careers")

faq_index = '<nav class="jump-links" aria-label="FAQ topics"><a href="#enquiries">Enquiries</a><a href="#services-help">Services</a><a href="#work-help">Work enquiries</a><a href="#website-help">Website help</a></nav>'
help_content = mast("Help & FAQs","What to know before you contact Rosh.","Find the details to include in a business enquiry, what to share if you’re looking for work, and how to get in touch.")
help_content += crumbs([("FAQs","")])+f'<div class="wrap">{faq_index}</div>'
help_content += faq_panel("Business enquiries",GENERAL[:3],anchor="enquiries")
help_content += faq_panel("Recruitment, security and facilities",[(s["faqs"][0]) for s in SERVICES],anchor="services-help")
help_content += faq_panel("Work enquiries",[GENERAL[3],("Should I send documents with my first email?","An introduction, area and availability are enough to start. Keep identity documents and bank details out of your initial message.")],anchor="work-help")
help_content += faq_panel("Website help",[("Does the contact form send my message?","The form sends your enquiry online when available. You can also prepare a draft and send it from your email app. Phone and direct email links are available on <a href='/contact'>Contact</a>."),("Where can I read the website policies?","See our <a href='/privacy'>Privacy notice</a>, <a href='/cookies'>Cookie notice</a> and <a href='/terms'>Website terms</a>.")],anchor="website-help")
page("/faqs","Employer & Work Enquiry FAQs","Answers on coverage, quotes, service requests, work enquiries and website contact options.",help_content+callout())

options = '<option value="" disabled selected>Select a service</option>'+''.join(f'<option value="{s["slug"]}">{s["name"]}</option>' for s in SERVICES)+'<option value="multiple">Multiple services or general enquiry</option>'
form = f'''<form id="enquiry" class="form" hidden>
<h2>Send a business enquiry.</h2><p>Send your enquiry online when available, or prepare a draft in your email app.</p>
<div class="form-fields"><label>Your name <input name="name" autocomplete="name" required maxlength="100"></label>
<label>Work email <input type="email" name="email" autocomplete="email" required maxlength="180"></label>
<label>Service <select name="service" required>{options}</select></label>
<label>Site postcode <small>(optional)</small><input name="postcode" autocomplete="postal-code" maxlength="12"></label></div>
<label>What do you need help with?<textarea name="message" required maxlength="1000" placeholder="Tell us the duties, dates and issue you need to solve."></textarea></label>
<small>Read our <a href="/privacy">privacy notice</a> for information about enquiries.</small>
<div hidden><label>Leave this field blank <input name="website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn" type="submit">Open email draft <span aria-hidden="true">↗</span></button>
<span role="status"></span><a class="draft-link" href="#" hidden>Open email draft</a></form>'''
contact = mast("Contact","Tell us what needs covering.","Share the work involved, where it will take place and the dates that matter.","coverage",button("Go to the enquiry form","#contact-details"))
contact += crumbs([("Contact","")])+f'''<section class="section" id="contact-details"><div class="wrap split contact-grid">
<div>{eyebrow("Business enquiries")}<h2>Talk to Rosh.</h2><p>Call if the details are easier to explain. Email if you already have a site brief.</p>
<address class="contact-list"><a href="tel:{PHONE}"><strong>Call us</strong><span>{TEL}</span></a>
<a href="mailto:{EMAIL}"><strong>Email us</strong><span>{EMAIL}</span></a>
<a href="{MAP}"><strong>Registered office</strong><span>{ADDRESS}</span><span class="text-link">Open map ↗</span></a></address>
</div>{form}</div></section>'''
contact += section("Before you enquire","Three details that help us respond.",recap([("Where","The work postcode and type of site."),("When","Start date, hours, frequency and any deadlines."),("What","The main duties, issue to address and priority.")]),style="tint")
contact += section("Work enquiries","Looking for your next opportunity?",button("Go to Careers","/careers",True),"Tell us what you do, where you can travel and your availability.")
page("/contact","Contact Rosh Workforce Services in Feltham","Phone, email, office details and a business enquiry form for Rosh Workforce Services Ltd.",contact,"coverage")

privacy = f'''<h2>Who handles your enquiry</h2><p>{NAME} handles enquiries sent to <a href="mailto:{EMAIL}">{EMAIL}</a>. Our registered office is {ADDRESS}.</p>
<h2>What you share and how it’s used</h2><p>If you email or call, we may use your contact details, the content of the enquiry and any site or work details you provide to reply and discuss next steps. When you submit the online form, our website and email delivery providers process your message to deliver it to our inbox. The email draft option opens your email app for you to send the message yourself. Please avoid sending identity documents or sensitive information in your initial enquiry.</p>
<h2>Website requests</h2><p>The hosting provider may record technical information from site requests, such as IP address and browser information, to deliver and protect the website. Your email provider will also handle email you send according to its own terms.</p>
<h2>Questions and your rights</h2><p>Contact us at the address above if you want to ask how your details are used or exercise a data protection right. You can also <a href="https://ico.org.uk/make-a-complaint/">contact the Information Commissioner’s Office</a>.</p>'''
cookies = '''<h2>Storage on this preview</h2><p>The website code does not set cookies or use web storage. The mobile menu and enquiry draft work in the current page.</p><h2>External links</h2><p>Links to external sites, including maps, can take you to services that use their own cookies and privacy terms.</p>'''
terms = f'''<h2>Website information</h2><p>These pages provide general information about making an enquiry. Availability, service scope, dates and prices are agreed separately.</p><h2>Images</h2><p>The AI-generated workplace images illustrate typical settings and do not depict Rosh staff, customers or premises.</p><h2>Company details</h2><p>{NAME} is registered in England and Wales under number 17588330. The registered office is {ADDRESS}.</p>'''

policies = [
    ("/privacy","Privacy notice","How initial enquiries and technical requests are handled.",privacy),
    ("/cookies","Cookie notice","Information on browser storage and external services.",cookies),
    ("/terms","Website terms","Company details, how to use the site and what the images represent.",terms)
]
for path, label, intro, contents in policies:
    links = "".join(f'<a href="{href}">{other}</a>' for href,other,_,_ in policies if href != path)
    body = mast("",label,intro)+crumbs([(label,"")])+f'''<section class="section"><div class="wrap policy-layout"><div class="prose">{contents}</div>
    <aside class="policy-side"><h2>Related information</h2>{links}<a href="/contact">Contact Rosh</a></aside></div></section>'''
    page(path,label,intro,body)
page("/404","Page not found","Find the right page for your Rosh Workforce Services enquiry.",mast("","That page couldn’t be found.","Return to the homepage, explore the services or get in touch.",action=button("Go to homepage","/")+button("Explore services","/services",True)+button("Contact us","/contact",True)))

NAV = [("Home","/"),("Services","/services"),("About","/about"),("FAQs","/faqs"),("Careers","/careers")]
organization = {
    "@context":"https://schema.org","@type":"Organization","@id":BASE+"/#organisation","name":NAME,
    "url":BASE,"logo":BASE+"/assets/logo.svg","email":EMAIL,"telephone":PHONE,"identifier":"17588330",
    "address":{"@type":"PostalAddress","streetAddress":"350 Staines Road","addressLocality":"Feltham","postalCode":"TW14 8DA","addressCountry":"GB"}
}
def layout(path, title, description, body, image):
    nav = ''.join(f'<a href="{href}"{" aria-current=page" if path==href else " class=current-section" if href=="/services" and path.startswith("/services/") else ""}>{label}</a>' for label,href in NAV)
    foot_services = ''.join(f'<a href="/services/{s["slug"]}">{s["name"]}</a>' for s in SERVICES)
    robots = '<meta name="robots" content="noindex,follow">' if PREVIEW or path=="/404" else ""
    canonical = f'<link rel="canonical" href="{BASE+path}">' if path!="/404" else ""
    image_file = IMAGES[image]["variants"][-1]["file"]
    seo_title = escape(title+" | Rosh Workforce Services")
    desc = escape(description)
    return f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{seo_title}</title><meta name="description" content="{desc}">{robots}{canonical}
<meta property="og:type" content="website"><meta property="og:title" content="{seo_title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE}/assets/{image_file}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#172119"><link rel="icon" href="/assets/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="/styles.css">
<script type="application/ld+json">{json.dumps(organization)}</script><script src="/main.js" defer></script></head>
<body><a class="skip" href="#main">Skip to content</a>
<div class="utility"><div class="wrap"><span>Based in Feltham, West London</span><a href="tel:{PHONE}">{TEL}</a></div></div>
<header><div class="wrap nav-shell">{brand()}<button class="btn secondary menu" type="button" aria-expanded="false" aria-controls="navigation">Menu <span aria-hidden="true">☰</span></button><nav id="navigation" aria-label="Main navigation">{nav}{button("Get in touch","/contact")}</nav></div></header>
<main id="main">{body}</main>
<footer><div class="wrap"><div class="foot">
<div>{brand()}<p>Recruitment, private security and facilities support enquiries from Feltham, West London.</p></div>
<div><strong>Services</strong>{foot_services}</div>
<div><strong>Explore</strong><a href="/about">About Rosh</a><a href="/faqs">FAQs</a><a href="/careers">Careers</a><a href="/contact">Contact</a></div>
<div><strong>Get in touch</strong><a href="tel:{PHONE}">{TEL}</a><a href="mailto:{EMAIL}">{EMAIL}</a><p>Registered office<br>{ADDRESS}</p></div></div>
<div class="fine"><span>{NAME} · 17588330 · England and Wales</span><a href="/privacy">Privacy</a><a href="/cookies">Cookies</a><a href="/terms">Website terms</a><span>AI-generated workplace imagery for illustration.</span></div></div></footer>
</body></html>'''

for path, content in pages.items():
    file = ROOT / ("index.html" if path == "/" else path.strip("/")+".html")
    file.parent.mkdir(exist_ok=True)
    file.write_text(layout(path,*content),encoding="utf-8")
urls = "".join(f"  <url><loc>{BASE+path}</loc></url>\n" for path in pages if path != "/404")
(ROOT/"sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
(ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\n" + ("" if PREVIEW else f"\nSitemap: {BASE}/sitemap.xml\n"))
