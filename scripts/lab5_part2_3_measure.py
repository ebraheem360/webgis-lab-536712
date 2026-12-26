import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

options = Options()
options.add_argument('--headless=new')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--window-size=1280,800')
options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})

driver = webdriver.Chrome(options=options)

# Enable Network domain via CDP to capture exact response sizes
driver.execute_cdp_cmd('Network.enable', {})

# 1. Measure /api/districts/?format=json
driver.get('http://127.0.0.1:8000/api/districts/?format=json')
time.sleep(2)
perf = driver.execute_script("""
  const entries = performance.getEntriesByType('navigation');
  return entries.map(e => ({name: e.name, transferSize: e.transferSize, encodedBodySize: e.encodedBodySize, decodedBodySize: e.decodedBodySize}));
""")
print("FULL JSON PERF:", json.dumps(perf))

# 2. Checkpoint 2: Real browsable API screenshot for Lahore (/api/districts/112/)
driver.get('http://127.0.0.1:8000/api/districts/112/')
time.sleep(1.5)
driver.save_screenshot(r'C:\webgis-lab\lab5\screenshots\checkpoint_2_browsable_api.png')
print("Saved checkpoint_2_browsable_api.png")

# 3. Part 3 measurements on map page
def measure_map_view(label):
    time.sleep(2.5)
    status_text = driver.find_element(By.ID, 'status').text
    res = driver.execute_script("""
      const list = performance.getEntriesByType('resource')
        .filter(e => e.name.includes('/api/districts/'));
      const last = list[list.length - 1];
      return {
        url: last ? last.name : null,
        transferSize: last ? last.transferSize : null,
        encodedBodySize: last ? last.encodedBodySize : null,
        decodedBodySize: last ? last.decodedBodySize : null,
        duration: last ? last.duration : null,
        center: [map.getCenter().lat, map.getCenter().lng],
        zoom: map.getZoom(),
        bounds: map.getBounds().toBBoxString()
      };
    """)
    print(f"VIEW [{label}]: status='{status_text}' | {json.dumps(res)}")
    return status_text, res

driver.get('http://127.0.0.1:8000/')
s1, r1 = measure_map_view("Islamabad zoom 9 (initial)")
driver.save_screenshot(r'C:\webgis-lab\lab5\screenshots\checkpoint_3_map_in_bbox.png')
print("Saved checkpoint_3_map_in_bbox.png")

# Zoom out to zoom 6
driver.execute_script("map.setZoom(6);")
s2, r2 = measure_map_view("Zoom 6")

# Zoom in on Lahore at zoom 11
driver.execute_script("map.setView([31.5497, 74.3436], 11);")
s3, r3 = measure_map_view("Lahore zoom 11")

driver.quit()

with open(r'C:\webgis-lab\lab5\screenshots\part3_measurements.json', 'w', encoding='utf-8') as f:
    json.dump({
        'full_json': perf,
        'initial_zoom9': {'status': s1, 'perf': r1},
        'zoom6': {'status': s2, 'perf': r2},
        'lahore_zoom11': {'status': s3, 'perf': r3},
    }, f, indent=2)

