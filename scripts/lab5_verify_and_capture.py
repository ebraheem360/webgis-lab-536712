import json
import time
import urllib.error
import urllib.request
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

BASE = "http://127.0.0.1:8000"
OUT_DIR = r"C:\webgis-lab\lab5\screenshots"

results = {}

def api_post(payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE}/api/facilities/",
        data=data,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))

# ---------------------------------------------------------
# 1. API validation tests (Part 5.3) + DELETE check
# ---------------------------------------------------------
print("--- Part 5.3 API Validation Tests ---")
f_sea = {
    "type": "Feature",
    "geometry": {"type": "Point", "coordinates": [64.0, 23.0]},
    "properties": {"name": "Sea Test", "kind": "water"},
}
st, body = api_post(f_sea)
print("Fail 1 (Sea [64.0, 23.0]):", st, body)
results["fail_sea"] = {"status": st, "body": body}

f_castle = {
    "type": "Feature",
    "geometry": {"type": "Point", "coordinates": [72.9906, 33.6423]},
    "properties": {"name": "Bad Kind Test", "kind": "castle"},
}
st, body = api_post(f_castle)
print("Fail 2 (kind=castle):", st, body)
results["fail_kind"] = {"status": st, "body": body}

f_swapped = {
    "type": "Feature",
    "geometry": {"type": "Point", "coordinates": [33.6423, 72.9906]},
    "properties": {"name": "Swapped Test", "kind": "school"},
}
st, body = api_post(f_swapped)
print("Fail 3 (Swapped [33.6423, 72.9906]):", st, body)
results["fail_swapped"] = {"status": st, "body": body}

# Check DELETE disallowed
req_del = urllib.request.Request(f"{BASE}/api/facilities/1/", method="DELETE")
try:
    with urllib.request.urlopen(req_del) as resp:
        del_status, del_body = resp.status, resp.read().decode("utf-8")
except urllib.error.HTTPError as e:
    del_status, del_body = e.code, e.read().decode("utf-8")
print("DELETE check:", del_status, del_body)
results["delete_check"] = {"status": del_status, "body": del_body}

# ---------------------------------------------------------
# Browser tests & REAL screenshots
# ---------------------------------------------------------
options = Options()
options.add_argument("--headless=new")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1280,820")
driver = webdriver.Chrome(options=options)

# Log into Django Admin (Checkpoint 4)
driver.get(f"{BASE}/admin/login/")
time.sleep(1)
driver.find_element(By.NAME, "username").send_keys("admin")
driver.find_element(By.NAME, "password").send_keys("admin123")
driver.find_element(By.XPATH, "//input[@type='submit']").click()
time.sleep(1.5)

driver.get(f"{BASE}/admin/facilities/facility/")
time.sleep(1.5)
driver.save_screenshot(f"{OUT_DIR}\\checkpoint_4_admin_facilities.png")
print("Saved checkpoint_4_admin_facilities.png")

# Checkpoint 5: Real POST via DRF Browsable API Raw data tab for IGIS, NUST
driver.get(f"{BASE}/api/facilities/")
time.sleep(1.5)
raw_tab = driver.find_element(By.XPATH, "//a[@href='#post-generic-content-form']")
raw_tab.click()
time.sleep(0.5)
textarea = driver.find_element(By.ID, "id__content")
textarea.clear()
textarea.send_keys(json.dumps({
    "type": "Feature",
    "geometry": {"type": "Point", "coordinates": [72.9906, 33.6423]},
    "properties": {"name": "IGIS, NUST", "kind": "school"},
}, indent=2))
driver.find_element(By.XPATH, "//div[@id='post-generic-content-form']//button[contains(text(), 'POST')]").click()
time.sleep(1.5)
driver.execute_script("window.scrollTo(0, 0);")
time.sleep(0.5)
driver.save_screenshot(f"{OUT_DIR}\\checkpoint_5_api_201.png")
print("Saved checkpoint_5_api_201.png")

pre_text = driver.find_element(By.CSS_SELECTOR, ".response-info pre").text
print("DRF 201 RESPONSE:\n", pre_text)
results["post_201_text"] = pre_text

# Check /api/facilities/?kind=health and ?dist=25000&point=72.9906,33.6423
with urllib.request.urlopen(f"{BASE}/api/facilities/?dist=25000&point=72.9906,33.6423&format=json") as r:
    near_data = json.loads(r.read().decode("utf-8"))
results["near_25km_api"] = [f["properties"]["name"] for f in near_data["features"]]
print("API ?dist=25000&point=72.9906,33.6423:", results["near_25km_api"])

# ---------------------------------------------------------
# Part 6.4 interactive tests (already logged into admin!)
# ---------------------------------------------------------
driver.get(f"{BASE}/")
time.sleep(3)

# Checkpoint 6: Show the Add a facility form open on the map
driver.execute_script("""
  document.querySelector('input[name="mode"][value="add"]').click();
  map.fire('click', { latlng: L.latLng(33.6844, 73.0479) });
""")
time.sleep(1)
driver.save_screenshot(f"{OUT_DIR}\\checkpoint_6_add_form.png")
print("Saved checkpoint_6_add_form.png")

# Test 6.4 (1): Sea error in Add form
driver.execute_script("""
  map.closePopup();
  map.fire('click', { latlng: L.latLng(23.0, 64.0) });
""")
time.sleep(0.5)
driver.find_element(By.ID, "f-name").send_keys("Arabian Sea Buoy")
driver.find_element(By.CSS_SELECTOR, ".add-form button[type='submit']").click()
time.sleep(1.5)
sea_err = driver.find_element(By.CSS_SELECTOR, ".add-form .error").text
print("Part 6.4 (1) Form Sea Error:", sea_err)
results["part6_sea_err"] = sea_err

# Test 6.4 (4a): Logged in to admin WITH CSRF token -> succeeds
csrf_ok = driver.execute_async_script("""
  const cb = arguments[arguments.length - 1];
  fetch(FACILITIES_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': CSRF_TOKEN },
    body: JSON.stringify({
      type: 'Feature',
      geometry: { type: 'Point', coordinates: [73.08, 33.65] },
      properties: { name: 'CSRF OK Test', kind: 'other' }
    })
  }).then(async r => cb({status: r.status, body: await r.json()}));
""")
print("Part 6.4 (4a) Logged in WITH X-CSRFToken:", csrf_ok["status"], csrf_ok["body"].get("properties", {}).get("name"))
results["part6_csrf_with_token"] = {"status": csrf_ok["status"], "id": csrf_ok["body"].get("id")}

# Test 6.4 (4b): Logged in to admin WITHOUT CSRF token -> 403 CSRF Failed
csrf_fail = driver.execute_async_script("""
  const cb = arguments[arguments.length - 1];
  fetch(FACILITIES_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      type: 'Feature',
      geometry: { type: 'Point', coordinates: [73.08, 33.65] },
      properties: { name: 'No CSRF Test', kind: 'other' }
    })
  }).then(async r => cb({status: r.status, body: await r.json()}));
""")
print("Part 6.4 (4b) Logged in WITHOUT X-CSRFToken:", csrf_fail)
results["part6_csrf_without_token"] = csrf_fail

# Test 6.4 (2): Add XSS payload name via escaped popup
xss_name = "<img src=x onerror=alert(1)> Test"
xss_add = driver.execute_async_script("""
  const cb = arguments[arguments.length - 1];
  const xname = arguments[0];
  fetch(FACILITIES_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': CSRF_TOKEN },
    body: JSON.stringify({
      type: 'Feature',
      geometry: { type: 'Point', coordinates: [73.01, 33.69] },
      properties: { name: xname, kind: 'other' }
    })
  }).then(async r => cb({status: r.status, body: await r.json()}));
""", xss_name)
xss_id = xss_add["body"].get("id")
# Check escaped output of facilityPopup
escaped_html = driver.execute_script("return facilityPopup({name: arguments[0], kind: 'other', district: 'Islamabad'});", xss_name)
print("Part 6.4 (2) Escaped popup HTML:", escaped_html)
results["part6_xss_escaped_html"] = escaped_html

# Test 6.4 (3): Verify unescaped popup triggers alert(1) in a safe popup DOM test
unescaped_alert = driver.execute_script("""
  window._xssTriggered = false;
  const origAlert = window.alert;
  window.alert = function(msg) { window._xssTriggered = msg; };
  const rawHtml = '<strong>' + arguments[0] + '</strong><br>other, in Islamabad';
  L.popup().setLatLng([33.69, 73.01]).setContent(rawHtml).openOn(map);
  return new Promise(resolve => setTimeout(() => {
    window.alert = origAlert;
    map.closePopup();
    resolve(window._xssTriggered);
  }, 600));
""", xss_name)
print("Part 6.4 (3) Unescaped alert triggered:", unescaped_alert)
results["part6_xss_unescaped_alert"] = unescaped_alert
results["temp_ids_to_clean"] = [csrf_ok["body"].get("id"), xss_id]

# ---------------------------------------------------------
# Checkpoint 7: 25 km search around NUST (with clean DB)
# ---------------------------------------------------------
driver.get(f"{BASE}/")
time.sleep(3)
driver.execute_script("""
  map.setView([33.66, 73.04], 10, { animate: false });
  document.querySelector('input[name="mode"][value="near"]').click();
""")
time.sleep(2)
driver.execute_script("""
  map.fire('click', { latlng: L.latLng(33.6423, 72.9906) });
""")
time.sleep(2)
popup_text = driver.find_element(By.CSS_SELECTOR, ".leaflet-popup-content").text
print("Checkpoint 7 popup text:\n", popup_text)
results["checkpoint7_popup"] = popup_text
driver.save_screenshot(f"{OUT_DIR}\\checkpoint_7_near_25km.png")
print("Saved checkpoint_7_near_25km.png")

driver.quit()

with open(f"{OUT_DIR}\\lab5_test_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("Done! Saved lab5_test_results.json")

