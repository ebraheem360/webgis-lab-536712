# Web GIS Laboratory 5: A Spatial API
**Querying and Collecting Data with GeoDjango, Django REST Framework, and PostGIS**

- **Course:** MS Remote Sensing and GIS
- **Institution:** Institute of Geographical Information Systems (IGIS), School of Civil and Environmental Engineering, National University of Sciences and Technology (NUST), Islamabad
- **Instructor:** Dr. Shahid Nawaz Khan
- **Author:** Muhammad Ibrahim
- **Repository:** [https://github.com/ebraheem360/webgis-lab-536712](https://github.com/ebraheem360/webgis-lab-536712)
- **Local Application:** `http://127.0.0.1:8000/` | **API Root:** `http://127.0.0.1:8000/api/` | **Admin:** `http://127.0.0.1:8000/admin/`

---

## Executive Summary

In Lab 4, the browser fetched every district polygon from Django on every page load and could only display read-only data. Laboratory 5 upgrades the application into a **read-and-write spatial API** built with **Django REST Framework (DRF)** and **`djangorestframework-gis`**:

```text
Leaflet in Browser  <====>  Django REST Framework  <====>  PostGIS (PostgreSQL 18)
asks for current view        filters, serializes,            stores geometries,
and sends new points         validates & guards CSRF         runs GiST spatial queries
```

1. **Viewport-Based Spatial Filtering (`InBBoxFilter`):** The map requests only the districts intersecting the current screen bounding box (`?in_bbox=W,S,E,N`), cutting payload size by **83.6% at zoom 9** and **97.7% at zoom 11**.
2. **Attribute & Distance Filtering:** Supports `?province=Sindh`, `?kind=school`, and PostGIS-backed radius search via `DistanceToPointFilter` (`?dist=25000&point=LNG,LAT`).
3. **Validated Spatial Data Collection (`Facility`):** Adds a `PointField(srid=4326)` model and accepts new points via `POST /api/facilities/`. PostGIS validates every incoming point is inside a district of Pakistan before saving and dynamically attaches the containing district via a spatial join on read.
4. **Security Hardening:** Restricts HTTP verbs via `http_method_names = ["get", "post", "head", "options"]`, requires Django's `X-CSRFToken` header on `POST`, escapes user-supplied popup HTML to prevent cross-site scripting (XSS), and disables marker event bubbling (`bubblingMouseEvents: false`).

---

## Environment & Versions

Lab 5 was copied from Lab 4 (excluding `venv` and `__pycache__`) into `C:\webgis-lab\lab5\` with a fresh virtual environment and uses the existing `webgis` PostGIS database containing all 160 districts.

- **Python:** `3.13.14` (supported by Django 6.1)
- **PostgreSQL / PostGIS:** `18.0` / `3.6.2` (reused from Lab 4)
- **GDAL / GEOS (via QGIS 3.38.3):** `3.9.2` / `3.12.2-CAPI-1.18.2`
- **Note on compatibility:** `djangorestframework-gis 1.3.0` does not yet list Django 6.1 or Python 3.14/3.13 as formally tested in its metadata, though its version constraints permit them. Every endpoint, filter, and migration in this lab ran cleanly with these versions.

---

## Checkpoint 1: Setup, `pip freeze`, and District Count

### Output of `pip freeze` (`lab5/requirements.txt`)
```text
asgiref==3.12.1
Django==6.1.2
django-filter==26.2
djangorestframework==3.18.3
djangorestframework-gis==1.3.0
psycopg==3.3.6
psycopg-binary==3.3.6
sqlparse==0.6.0
tzdata==2026.5
```

### District Count Check
```powershell
python manage.py shell -c "print('District count:', District.objects.count())"
```
```text
15 objects imported automatically (use -v 2 for details).

District count: 160
```

---

## Checkpoint 2: First GeoJSON API (Browsable API & Full Size)

- Installed apps updated in `webgis/settings.py` with `"rest_framework"`, `"rest_framework_gis"`, and `"django_filters"`.
- Added `districts/serializers.py` (`DistrictSerializer` inheriting `GeoFeatureModelSerializer`), updated `districts/views.py` (`DistrictViewSet` inheriting `ReadOnlyModelViewSet`), deleted `districts/urls.py`, and wired `DefaultRouter` in `webgis/urls.py`.
- Verified endpoints:
  - `/api/` → `{"districts":"http://127.0.0.1:8000/api/districts/"}` (later extended with `facilities`)
  - `/api/districts/?format=json` → **160 features**, **934,929 bytes (913.0 KB)** decoded body (**935,229 bytes** transferred including HTTP headers)
  - `/api/districts/112/` → Lahore District GeoJSON Feature in the DRF browsable API
  - `/api/districts/?province=Sindh&format=json` → **29 features**, **158,312 bytes (154.6 KB)**
  - `/api/districts/?in_bbox=74.0,31.2,74.7,31.8&format=json` → **4 features** (`Kasur`, `Lahore`, `Nankana Sahib`, `Sheikhupura`), **27,567 bytes (26.9 KB)**

![Checkpoint 2: Lahore in the DRF Browsable API](screenshots/checkpoint_2_browsable_api.png)
*Figure 1 (Checkpoint 2): District detail view (`GET /api/districts/112/`, Lahore) rendered in the Django REST Framework browsable API.*

---

## Checkpoint 3: Viewport Loading & Measurement Table

`DistrictViewSet` uses `filter_backends = [InBBoxFilter, DjangoFilterBackend]` with `bbox_filter_field = "geom"`, `bbox_filter_include_overlapping = True`, and `filterset_fields = ["province"]`.

The map template (`districts/templates/districts/map.html`) initializes an empty `L.geoJSON(null, ...)` layer and calls `loadDistrictsInView()` on `moveend`, cancelling stale in-flight fetches with `AbortController`.

### Measurement Table (Part 3.3)
Measured in headless Chrome (`1280×800` viewport) against the live server using the browser's Resource/Navigation Timing API and the map status line:

| View | Districts | Size (Decoded Body / Status) | Transferred (incl. Headers) | Savings vs. Full File |
| :--- | ---: | ---: | ---: | ---: |
| `/api/districts/?format=json`, everything | 160 | 913 KB (934,929 bytes) | 935,229 bytes | Baseline (0%) |
| The map as it opens, Islamabad at zoom 9 | 30 | 150 KB (153,152 bytes) | 153,452 bytes | **−83.6%** |
| Zoomed out to zoom 6 (centered on Islamabad) | 130 | 725 KB (742,526 bytes) | 742,826 bytes | **−20.6%** |
| Zoomed in on Lahore at zoom 11 | 3 | 21 KB (21,581 bytes) | 21,881 bytes | **−97.7%** |

Sample `in_bbox` request URL at initial load (zoom 9):
```text
http://127.0.0.1:8000/api/districts/?in_bbox=71.2711,32.9280,74.7263,34.2686
```
- **Response size:** `153,152 bytes` (`150 KB` displayed in status bar), `153,452 bytes` transferred, `608 ms` duration.
- Note on zoom 6: calling `map.setZoom(6)` from Islamabad was clamped slightly by `maxBounds`, covering bounding box `55.6787,28.0720,83.3203,38.7883` and returning 130 districts (`725 KB`).

![Checkpoint 3: Map Loaded via in_bbox Request](screenshots/checkpoint_3_map_in_bbox.png)
*Figure 2 (Checkpoint 3): Initial map view centered on Islamabad at zoom 9 showing only the 30 districts intersecting the viewport (`30 districts in view, 150 KB`).*

---

## Checkpoint 4: The `facilities` Model, `sqlmigrate`, and Admin

Created the `facilities` app with `Facility` (`name`, `kind` with 4 choices, `added` with `auto_now_add=True`, and `geom = models.PointField(srid=4326)`) and registered `FacilityAdmin(admin.GISModelAdmin)`.

### Output of `python manage.py sqlmigrate facilities 0001`
```sql
BEGIN;
--
-- Create model Facility
--
CREATE TABLE "facilities_facility" ("id" bigint NOT NULL PRIMARY KEY GENERATED BY DEFAULT AS IDENTITY, "name" varchar(100) NOT NULL, "kind" varchar(10) NOT NULL, "added" timestamp with time zone NOT NULL, "geom" geometry(POINT,4326) NOT NULL);
CREATE INDEX "facilities_facility_geom_ba199118_id" ON "facilities_facility" USING GIST ("geom");
COMMIT;
```

### Comparison with `districts_district` (Lab 4)
| Table | Geometry Column Definition | Spatial Index |
| :--- | :--- | :--- |
| `districts_district` (Lab 4) | `"geom" geometry(MULTIPOLYGON,4326) NOT NULL` | `USING GIST ("geom")` |
| `facilities_facility` (Lab 5) | `"geom" geometry(POINT,4326) NOT NULL` | `USING GIST ("geom")` |

Both tables enforce EPSG:4326 and receive an automatic GiST spatial index; only the geometry type differs (`POINT` vs `MULTIPOLYGON`).

### Initial Three Facilities Added
1. **PIMS Hospital** (`health`) — Islamabad (`73.0515, 33.7062`, within 25 km of NUST)
2. **Rawal Dam Water Plant** (`water`) — Islamabad (`73.1272, 33.7031`, within 25 km of NUST)
3. **Jinnah Hospital** (`health`) — Lahore (`74.3007, 31.4847`, outside 25 km of NUST)

![Checkpoint 4: Facilities List in Django Admin](screenshots/checkpoint_4_admin_facilities.png)
*Figure 3 (Checkpoint 4): Django admin displaying the three seeded facilities with kind filter and search bar.*

---

## Checkpoint 5: Read-and-Write Spatial API (`POST` Validation)

Configured `FacilitySerializer` (`district` computed dynamically via `District.objects.filter(geom__contains=facility.geom).first()`, `added` read-only, `validate_geom` rejecting points outside every district) and `FacilityViewSet` (`http_method_names = ["get", "post", "head", "options"]`, registered at `/api/facilities/`).

### Valid `POST` (`IGIS, NUST`)
Sent via the DRF browsable API **Raw data** tab:
```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [72.9906, 33.6423] },
  "properties": { "name": "IGIS, NUST", "kind": "school" }
}
```
Returned **`HTTP 201 Created`** with `"id": 4` and dynamically computed `"district": "Islamabad"`:

![Checkpoint 5: HTTP 201 Created in DRF Browsable API](screenshots/checkpoint_5_api_201.png)
*Figure 4 (Checkpoint 5): DRF browsable API response showing `HTTP 201 Created`, `Allow: GET, POST, HEAD, OPTIONS`, and `"district": "Islamabad"` computed by PostGIS.*

### Three Failing `POST` Requests (Verbatim Responses)

| Test Case | Payload Difference | HTTP Status | Verbatim API Response |
| :--- | :--- | :---: | :--- |
| **1. Point in the Arabian Sea** | `"coordinates": [64.0, 23.0]` | `400 Bad Request` | `{"geom": ["This point is not inside any district of Pakistan."]}` |
| **2. Invalid `kind` choice** | `"kind": "castle"` | `400 Bad Request` | `{"kind": ["\"castle\" is not a valid choice."]}` |
| **3. Swapped NUST coordinates** | `"coordinates": [33.6423, 72.9906]` | `400 Bad Request` | `{"geom": ["This point is not inside any district of Pakistan."]}` |

Additionally, testing `DELETE /api/facilities/1/` returned **`405 Method Not Allowed`**: `{"detail":"Method \"DELETE\" not allowed."}` confirming `http_method_names` blocks destructive operations.

---

## Checkpoint 6: Collecting Data from the Map & Security Tests

Updated `map.html` with `FACILITIES_URL`, `CSRF_TOKEN`, a dedicated `facilities` pane (`zIndex = 450`), `escapeHtml()`, `facilityLayer` with `bubblingMouseEvents: false`, and the `addForm()` popup workflow.

![Checkpoint 6: Add Facility Form Open on Map](screenshots/checkpoint_6_add_form.png)
*Figure 5 (Checkpoint 6): Map in **Add a facility** mode with the new-facility popup form open over Islamabad, alongside existing colored facility markers.*

### Notes from the Four Tests (Section 6.4)
1. **Adding a facility in the Arabian Sea (`[64.0, 23.0]`):** The form submitted via `fetch` to `/api/facilities/`. The server returned HTTP `400`, the popup stayed open without reloading or adding a marker, and the inline `.error` box displayed (via `.textContent`):
   > `This point is not inside any district of Pakistan.`
2. **Adding `<img src=x onerror=alert(1)> Test` with `escapeHtml` enabled:** The record saved with HTTP `201`. Switching to **Look** and opening its popup rendered the literal characters `<img src=x onerror=alert(1)> Test` as harmless text—no broken image element was created and no JavaScript executed. Verified popup HTML output:
   ```html
   <strong>&lt;img src=x onerror=alert(1)&gt; Test</strong><br>other, in Islamabad
   ```
3. **Removing `escapeHtml` (using raw `p.name`):** The browser parsed the facility name as HTML markup, created an `<img>` element with invalid `src=x`, and immediately fired the `onerror` handler—triggering `alert(1)`! `escapeHtml` was restored immediately and the test record was deleted from PostgreSQL afterwards.
4. **Logged in to Django admin with vs. without `X-CSRFToken`:**
   - **With** `'X-CSRFToken': CSRF_TOKEN`: `POST` returned **`201 Created`** and saved the facility normally.
   - **Without** `X-CSRFToken` (while still logged in to admin in the same browser session): `POST` failed with **`403 Forbidden`**:
     ```json
     {"detail": "CSRF Failed: CSRF token missing."}
     ```
   - `X-CSRFToken` was restored immediately and the temporary test record was deleted.

---

## Checkpoint 7: Find Facilities Within 25 km (Extension)

Added `DistanceToPointFilter` with `distance_filter_field = "geom"` and `distance_filter_convert_meters = True` to `FacilityViewSet`.

- **Direct API test:** `GET /api/facilities/?dist=25000&point=72.9906,33.6423&format=json` returned **3 facilities**:
  1. `IGIS, NUST`
  2. `Rawal Dam Water Plant`
  3. `PIMS Hospital`
  *(Jinnah Hospital in Lahore was excluded.)*
- **Map test:** Switching to **Find within 25 km** and clicking NUST (`33.6423, 72.9906`) draws a purple 25 km `L.circle` (ground metres) and displays the matching popup listing all 3 facilities inside the circle and none outside.

![Checkpoint 7: 25 km Spatial Search Around NUST](screenshots/checkpoint_7_near_25km.png)
*Figure 6 (Checkpoint 7): **Find within 25 km** mode centered on NUST H-12, showing the purple 25 km ground-metre circle and the popup returning 3 facilities inside the radius.*

---

## Answers to Questions (Section 8.2)

### 1. Why does loading by view save so much at zoom 9 and so little at zoom 6? What would help at the scale of the whole country?
From the Part 3 measurements, the full dataset is **913 KB (160 districts)**. At **zoom 9** (Islamabad), the viewport covers only a small region touching **30 districts** (**150 KB**, saving **83.6%**); at **zoom 11** (Lahore), only **3 districts** touch the viewport (**21 KB**, saving **97.7%**). At **zoom 6**, however, the viewport spans almost the entire country (**130 districts**, **725 KB**, saving only **20.6%**). Because `in_bbox` still sends the full detailed vertices for every district inside the rectangle, bounding-box filtering stops helping once most districts are visible.

**What would help at country scale:**
- **Geometry simplification by zoom level** (e.g., PostGIS `ST_SimplifyPreserveTopology` with a larger tolerance at zoom 5–6 and full detail at zoom 10+).
- **Vector tiles (MVT)** via `ST_AsMVT`, which automatically clip, simplify, and cache tile geometry per zoom level.
- **HTTP compression (gzip/Brotli)** on the server, since GeoJSON text compresses dramatically over the wire, or **caching / ETag headers** and **attribute stripping** at low zoom.

### 2. The facility's district is worked out each time it is sent, instead of being stored. Give one advantage and one cost.
- **Advantage (Always consistent / single source of truth):** Because `district` is computed on demand from the `districts_district` polygons (`District.objects.filter(geom__contains=facility.geom).first()`), it can **never go out of date** if a district boundary is edited, split, or corrected—or if a facility's point is moved in the admin.
- **Cost (Repeated query overhead / N+1 queries):** Every `GET` executes an extra PostGIS `ST_Contains` query **once per facility** in Python (`SerializerMethodField`). With 4 facilities this is negligible, but returning 10,000 facilities would trigger 10,000 separate database queries per request unless replaced by a spatial join, annotated queryset, materialized/generated column, or trigger-maintained cache.

### 3. The map already stops you clicking in the sea, so why must the server check the point as well?
Client-side checks (like Leaflet `maxBounds` or form validation) only constrain a polite user clicking inside the official web page—and `maxBounds` is a rectangle covering Pakistan, so it still includes the Arabian Sea south of Karachi and parts of neighboring countries! Even more importantly, **anyone can bypass the browser entirely** using `curl`, Python `requests`, Postman, browser DevTools, or the DRF browsable API to send arbitrary coordinates directly to `POST /api/facilities/`. The server is the only boundary you control, so `validate_geom()` in the serializer must enforce data integrity before anything is written to PostGIS.

### 4. Why did posting fail only after you logged in to the admin?
Django REST Framework uses **`SessionAuthentication`** by default alongside anonymous access.
- When **logged out** (anonymous), there is no session authentication cookie to hijack, so DRF skips CSRF enforcement and the `POST` succeeds even without `X-CSRFToken`.
- Once you **log in to the admin** in the same browser, the browser automatically attaches your `sessionid` cookie to every request to `127.0.0.1:8000`. That cookie represents authenticated privilege that a malicious third-party website could abuse via cross-site request forgery (CSRF), so DRF activates CSRF verification and rejects any state-changing request missing the matching `X-CSRFToken` header with `403 Forbidden: CSRF Failed: CSRF token missing.` Sending the token always ensures requests work in both states.

### 5. What happened in step 3 of Part 6.4, and who would it affect on a real site?
When `escapeHtml(p.name)` was replaced with raw `p.name`, Leaflet inserted the stored facility name `<img src=x onerror=alert(1)> Test` straight into the popup's HTML (`innerHTML`). The browser parsed it as a real `<img>` element, failed to load `src=x`, and executed the JavaScript inside `onerror`—popping up `alert(1)`.

This is **stored cross-site scripting (XSS)**. On a real site, it would affect **every single user who subsequently opens that facility's popup**—including general visitors **and logged-in administrators** reviewing submitted points. Because injected JavaScript runs with the full origin permissions of the site, an attacker could steal data, perform authenticated API/admin actions on a victim's behalf, deface the map, or redirect users elsewhere.

### 6. What must exist before this API can safely allow `DELETE`?
Before enabling `DELETE` (or `PUT`/`PATCH`) on `/api/facilities/`, the API must have:
1. **Authentication** (`login`/tokens) so the server knows *who* is making the request (no anonymous deletions).
2. **Authorization / Permissions** (e.g., DRF permission classes checking roles or object ownership—only admins, staff editors, or the creator of a record may delete it).
3. **Audit logging / soft deletion** (optional but strongly recommended for geospatial maintenance: recording who deleted what and when, or marking records inactive/archived so accidental or malicious deletions can be recovered).
4. **CSRF protection** (for session-authenticated browser clients) and ideally **rate limiting** so a compromised account cannot wipe out the table quickly.

---

## Repository Hygiene

`lab5/.gitignore` excludes `venv/`, `__pycache__/`, `*.pyc`, and `db.sqlite3`. Before committing, `git status` was verified to confirm `lab5/venv/` is **not** tracked.
