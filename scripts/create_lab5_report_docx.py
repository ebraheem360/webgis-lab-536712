import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, hex_color):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

doc = Document()

for s in doc.sections:
    s.top_margin = Inches(0.85)
    s.bottom_margin = Inches(0.85)
    s.left_margin = Inches(0.9)
    s.right_margin = Inches(0.9)

# Title
p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_before = Pt(0)
p_title.paragraph_format.space_after = Pt(4)
r_title = p_title.add_run("Web GIS Laboratory 5: A Spatial API")
r_title.font.name = "Calibri"
r_title.font.size = Pt(24)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(31, 78, 121)

p_sub = doc.add_paragraph()
p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_sub.paragraph_format.space_after = Pt(14)
r_sub = p_sub.add_run("Querying and Collecting Data with GeoDjango, Django REST Framework, and PostGIS")
r_sub.font.name = "Calibri"
r_sub.font.size = Pt(12.5)
r_sub.font.color.rgb = RGBColor(89, 89, 89)

# Metadata box
meta_table = doc.add_table(rows=5, cols=2)
meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
meta_table.autofit = False

metadata = [
    ("Course & Department", "MS Remote Sensing and GIS | Institute of Geographical Information Systems (IGIS)"),
    ("Institution", "National University of Sciences and Technology (NUST), Islamabad"),
    ("Instructor", "Dr. Shahid Nawaz Khan"),
    ("Student Author", "Muhammad Ibrahim"),
    ("Repository & Endpoints", "https://github.com/ebraheem360/webgis-lab-536712\nLocal: http://127.0.0.1:8000/ | API: /api/ | Admin: /admin/"),
]

for i, (k, v) in enumerate(metadata):
    ck, cv = meta_table.cell(i, 0), meta_table.cell(i, 1)
    ck.width, cv.width = Inches(2.1), Inches(4.6)
    set_cell_background(ck, "EEF3F8")
    set_cell_background(cv, "FAFAFA")
    set_cell_margins(ck, 65, 65, 100, 100)
    set_cell_margins(cv, 65, 65, 100, 100)
    rk = ck.paragraphs[0].add_run(k)
    rk.font.name, rk.font.size, rk.font.bold = "Calibri", Pt(9.5), True
    rk.font.color.rgb = RGBColor(31, 78, 121)
    rv = cv.paragraphs[0].add_run(v)
    rv.font.name, rv.font.size = "Calibri", Pt(9.5)
    rv.font.color.rgb = RGBColor(50, 50, 50)

def add_h1(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(15)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name, r.font.size, r.font.bold = "Calibri", Pt(14.5), True
    r.font.color.rgb = RGBColor(31, 78, 121)
    return h

def add_h2(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.space_after = Pt(3)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name, r.font.size, r.font.bold = "Calibri", Pt(11.5), True
    r.font.color.rgb = RGBColor(46, 117, 182)
    return h

def add_p(text, bold_prefix=None, space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name, rb.font.size, rb.font.bold = "Calibri", Pt(10), True
        rb.font.color.rgb = RGBColor(30, 30, 30)
    r = p.add_run(text)
    r.font.name, r.font.size = "Calibri", Pt(10)
    r.font.color.rgb = RGBColor(50, 50, 50)
    return p

def add_code(text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.cell(0, 0)
    c.width = Inches(6.7)
    set_cell_background(c, "F4F6F8")
    set_cell_margins(c, 70, 70, 110, 110)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(text)
    r.font.name, r.font.size = "Consolas", Pt(8.5)
    r.font.color.rgb = RGBColor(35, 55, 59)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

def add_table(headers, rows):
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = t.cell(0, j)
        set_cell_background(c, "1F4E79")
        set_cell_margins(c, 60, 60, 80, 80)
        r = c.paragraphs[0].add_run(h)
        r.font.name, r.font.size, r.font.bold = "Calibri", Pt(9.2), True
        r.font.color.rgb = RGBColor(255, 255, 255)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i + 1, j)
            set_cell_background(c, "F2F5F8" if i % 2 == 1 else "FFFFFF")
            set_cell_margins(c, 55, 55, 80, 80)
            r = c.paragraphs[0].add_run(str(val))
            r.font.name, r.font.size = "Calibri", Pt(9)
            if j == 0:
                r.font.bold = True
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

def add_img(img_path, caption):
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(5)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.add_run().add_picture(img_path, width=Inches(6.2))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(8)
        r_cap = p_cap.add_run(caption)
        r_cap.font.name, r_cap.font.size, r_cap.font.italic = "Calibri", Pt(9), True
        r_cap.font.color.rgb = RGBColor(89, 89, 89)

# Content
add_h1("1. Overview & Software Versions")
add_p("Laboratory 5 converts the read-only GeoDjango map from Lab 4 into a read-and-write spatial API using Django REST Framework (DRF) and djangorestframework-gis. The project lives in lab5/ (copied from lab4/ without venv or __pycache__), connects to the existing PostgreSQL 18 / PostGIS 3.6.2 database (webgis, 160 districts), and uses Python 3.13.14, Django 6.1.2, GDAL 3.9.2, and GEOS 3.12.2 (via QGIS 3.38.3).")
add_p("Note: djangorestframework-gis 1.3.0 does not yet list Django 6.1 or Python 3.13/3.14 as formally tested in its package metadata, though its dependency constraints allow them. Every endpoint, filter, and migration in this lab worked cleanly.")

add_h1("2. Checkpoint 1: pip freeze and District Count")
add_code("""asgiref==3.12.1
Django==6.1.2
django-filter==26.2
djangorestframework==3.18.3
djangorestframework-gis==1.3.0
psycopg==3.3.6
psycopg-binary==3.3.6
sqlparse==0.6.0
tzdata==2026.5""")
add_code("""PS C:\\webgis-lab\\lab5> .\\venv\\Scripts\\python.exe manage.py shell -c "print('District count:', District.objects.count())"
15 objects imported automatically (use -v 2 for details).

District count: 160""")

add_h1("3. Checkpoint 2: District GeoJSON API")
add_p("DistrictSerializer (GeoFeatureModelSerializer) and DistrictViewSet (ReadOnlyModelViewSet) were registered with DRF's DefaultRouter under /api/districts/, replacing the custom views from Lab 4. The full list at /api/districts/?format=json returned 160 features (934,929 bytes / 913.0 KB decoded body; 935,229 bytes transferred including HTTP headers). Testing /api/districts/?province=Sindh returned 29 features (154.6 KB), and /api/districts/?in_bbox=74.0,31.2,74.7,31.8 returned 4 features (Kasur, Lahore, Nankana Sahib, Sheikhupura; 26.9 KB).")
add_img(r"C:\webgis-lab\lab5\screenshots\checkpoint_2_browsable_api.png", "Figure 1 (Checkpoint 2): Lahore District (ID 112) viewed in the Django REST Framework browsable API.")

add_h1("4. Checkpoint 3: Viewport Loading & Measurement Table")
add_p("With InBBoxFilter (bbox_filter_include_overlapping = True) and DjangoFilterBackend enabled on DistrictViewSet, the Leaflet map now loads only districts intersecting the current view on moveend, cancelling stale fetches with AbortController. Measurements were captured in headless Chrome (1280×800 viewport):")
add_table(
    ["View", "Districts", "Size (Decoded / Status)", "Transferred", "Savings"],
    [
        ("/api/districts/?format=json, everything", "160", "913 KB (934,929 B)", "935,229 B", "Baseline"),
        ("Initial load, Islamabad at zoom 9", "30", "150 KB (153,152 B)", "153,452 B", "-83.6%"),
        ("Zoomed out to zoom 6 (Islamabad)", "130", "725 KB (742,526 B)", "742,826 B", "-20.6%"),
        ("Zoomed in on Lahore at zoom 11", "3", "21 KB (21,581 B)", "21,881 B", "-97.7%"),
    ],
)
add_p("Initial in_bbox request URL: http://127.0.0.1:8000/api/districts/?in_bbox=71.2711,32.9280,74.7263,34.2686 (153,152 bytes body, 153,452 bytes transferred, 608 ms).")
add_img(r"C:\webgis-lab\lab5\screenshots\checkpoint_3_map_in_bbox.png", "Figure 2 (Checkpoint 3): Initial map view at zoom 9 displaying 30 districts in view (150 KB).")

add_h1("5. Checkpoint 4: Facility Model, sqlmigrate, and Admin")
add_p("Added the facilities app with Facility (name, kind with 4 choices, added timestamp, and geom PointField(srid=4326)) and FacilityAdmin(admin.GISModelAdmin). Output of python manage.py sqlmigrate facilities 0001:")
add_code("""BEGIN;
--
-- Create model Facility
--
CREATE TABLE "facilities_facility" ("id" bigint NOT NULL PRIMARY KEY GENERATED BY DEFAULT AS IDENTITY, "name" varchar(100) NOT NULL, "kind" varchar(10) NOT NULL, "added" timestamp with time zone NOT NULL, "geom" geometry(POINT,4326) NOT NULL);
CREATE INDEX "facilities_facility_geom_ba199118_id" ON "facilities_facility" USING GIST ("geom");
COMMIT;""")
add_p("Compared with Lab 4's districts_district table (geometry(MULTIPOLYGON,4326) with a GiST index), facilities_facility uses geometry(POINT,4326) and also receives an automatic GiST spatial index. Three initial facilities were added: PIMS Hospital (health, Islamabad), Rawal Dam Water Plant (water, Islamabad), and Jinnah Hospital (health, Lahore).")
add_img(r"C:\webgis-lab\lab5\screenshots\checkpoint_4_admin_facilities.png", "Figure 3 (Checkpoint 4): Facilities list in Django admin with kind filter and search bar.")

add_h1("6. Checkpoint 5: Read-and-Write Facility API & Validation")
add_p("FacilitySerializer computes district dynamically via PostGIS ST_Contains (geom__contains), marks added as read-only, and validates in validate_geom() that every incoming point falls inside a district of Pakistan. FacilityViewSet sets http_method_names = ['get', 'post', 'head', 'options'] so anonymous visitors cannot modify or delete existing records (DELETE returns 405 Method Not Allowed).")
add_img(r"C:\webgis-lab\lab5\screenshots\checkpoint_5_api_201.png", "Figure 4 (Checkpoint 5): POST /api/facilities/ in the DRF browsable API returning HTTP 201 Created with district 'Islamabad'.")
add_h2("Three Failing POST Requests (Verbatim Error Messages)")
add_table(
    ["Test Case", "Status", "API Response"],
    [
        ("1. Arabian Sea [64.0, 23.0]", "400 Bad Request", '{"geom": ["This point is not inside any district of Pakistan."]}'),
        ('2. Invalid kind "castle"', "400 Bad Request", '{"kind": ["\\"castle\\" is not a valid choice."]}'),
        ("3. Swapped NUST [33.6423, 72.9906]", "400 Bad Request", '{"geom": ["This point is not inside any district of Pakistan."]}'),
    ],
)

add_h1("7. Checkpoint 6: Collecting Data from the Map & Security Tests")
add_p("The map template adds a facilities pane (zIndex 450), circleMarker layer with bubblingMouseEvents: false, escapeHtml(), CSRF_TOKEN forwarding, and the Add a facility popup form.")
add_img(r"C:\webgis-lab\lab5\screenshots\checkpoint_6_add_form.png", "Figure 5 (Checkpoint 6): New facility form popup open on the map in Add mode.")
add_h2("Notes from the Four Tests (Section 6.4)")
add_p("Clicking the Arabian Sea [64.0, 23.0] and clicking Save returned HTTP 400 and displayed the inline error via .textContent: 'This point is not inside any district of Pakistan.' No marker was added and the page did not reload.", bold_prefix="1. Point in Arabian Sea: ")
add_p("Saved cleanly (HTTP 201). Opening its popup in Look mode rendered the raw characters '<img src=x onerror=alert(1)> Test' as literal text with no image tag created and no JavaScript executed (escaped HTML: <strong>&lt;img src=x onerror=alert(1)&gt; Test</strong><br>other, in Islamabad).", bold_prefix="2. XSS payload with escapeHtml: ")
add_p("Replacing escapeHtml(p.name) with raw p.name caused Leaflet to inject an <img> element into the DOM; the broken image triggered onerror and fired alert(1). Restored escapeHtml immediately and deleted the test row.", bold_prefix="3. XSS payload without escapeHtml: ")
add_p("While logged in to the admin in the same browser, POSTing with X-CSRFToken succeeded (HTTP 201 Created). Removing X-CSRFToken caused the POST to fail with HTTP 403 Forbidden: {\"detail\": \"CSRF Failed: CSRF token missing.\"}. Restored the header and deleted the test row.", bold_prefix="4. CSRF check while logged in to admin: ")

add_h1("8. Checkpoint 7: Find Facilities Within 25 km (Extension)")
add_p("Added DistanceToPointFilter (distance_filter_field = 'geom', distance_filter_convert_meters = True) to FacilityViewSet. Querying GET /api/facilities/?dist=25000&point=72.9906,33.6423 returned 3 facilities: IGIS, NUST; Rawal Dam Water Plant; and PIMS Hospital. Jinnah Hospital (Lahore) was excluded. Clicking NUST in Find within 25 km mode draws the matching purple 25 km ground-metre L.circle and popup.")
add_img(r"C:\webgis-lab\lab5\screenshots\checkpoint_7_near_25km.png", "Figure 6 (Checkpoint 7): 25 km radius search centered on NUST H-12 returning 3 facilities inside the purple circle.")

add_h1("9. Answers to Questions (Section 8.2)")

add_h2("Question 1: Zoom 9 vs. Zoom 6 Savings & Country-Scale Improvements")
add_p("At zoom 9 (Islamabad), only 30 of 160 districts touch the viewport (150 KB vs. 913 KB, saving 83.6%). At zoom 11 (Lahore), only 3 districts load (21 KB, saving 97.7%). At zoom 6, however, the bounding box covers most of Pakistan (130 districts, 725 KB, saving only 20.6%) while still sending full vertex detail for every polygon. At country scale, performance can be improved using zoom-dependent geometry simplification (ST_SimplifyPreserveTopology), vector tiles (ST_AsMVT) that clip and simplify per zoom level, HTTP gzip/Brotli compression, and omitting unnecessary attributes at low zooms.")

add_h2("Question 2: Computing district on Read vs. Storing It")
add_p("Advantage: Computing district dynamically with PostGIS guarantees it can never go out of date if a district boundary is corrected or a facility is moved. Cost: Every GET request runs an extra ST_Contains query per facility (N+1 queries). That is negligible for 4 points, but returning 10,000 facilities would execute 10,000 extra queries unless replaced by a spatial join, annotated queryset, or trigger-maintained column.")

add_h2("Question 3: Why Must the Server Validate Points Too?")
add_p("Client-side UI limits only guide honest users in a browser—and maxBounds is a rectangle that still includes the Arabian Sea and parts of neighboring countries. Anyone can bypass the map completely using curl, Python, Postman, or the DRF browsable API to POST arbitrary coordinates. The server is the only trust boundary, so validate_geom() must check PostGIS before saving.")

add_h2("Question 4: Why Did POST Fail Only After Logging in to Admin?")
add_p("DRF's SessionAuthentication skips CSRF checks for anonymous requests because there is no login cookie to hijack. Once you log in to the admin in the same browser, the browser attaches your sessionid cookie to every request to 127.0.0.1:8000. DRF then enforces CSRF protection to block cross-site request forgery, rejecting any POST missing X-CSRFToken with 403 Forbidden: CSRF Failed: CSRF token missing.")

add_h2("Question 5: What Happened in Part 6.4 Step 3, and Who Is Affected?")
add_p("Without escapeHtml, the facility name <img src=x onerror=alert(1)> Test was injected as raw HTML into the popup. The browser created the <img> tag, failed to load src=x, and ran the onerror JavaScript (alert(1)). This is stored cross-site scripting (XSS): on a real site it affects every visitor who opens that popup—including logged-in administrators—allowing attackers to steal data or perform actions under the victim's session.")

add_h2("Question 6: What Must Exist Before Allowing DELETE?")
add_p("Before allowing DELETE (or PUT/PATCH), the API requires: (1) authentication so the server knows who sent the request, (2) authorization/permission checks limiting deletion to admins, staff editors, or record owners, (3) audit logging or soft deletion so accidental or malicious removals can be traced and recovered, and (4) CSRF protection (for session auth) and rate limiting.")

output_docx = r"C:\webgis-lab\lab5\report.docx"
doc.save(output_docx)
print(f"Saved {output_docx}")
