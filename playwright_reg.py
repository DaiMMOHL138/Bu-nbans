# pip install playwright

# playwright install

import asyncio
import random
import string
import requests

import time

from playwright_stealth import Stealth

from playwright.async_api import async_playwright

UA_LIST = [
	# Chrome - Windows
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.5993.117 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.105 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.71 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.6167.85 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.94 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.6312.86 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.6367.60 Safari/537.36",

	# Edge - Windows
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.5993.117 Safari/537.36 Edg/118.0.2088.76",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.105 Safari/537.36 Edg/119.0.2151.72",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.71 Safari/537.36 Edg/120.0.2210.61",

	# Firefox - Windows
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:118.0) Gecko/20100101 Firefox/118.0",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:119.0) Gecko/20100101 Firefox/119.0",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0",

	# Chrome - Windows 11 style (same UA format, vẫn hợp lệ)
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.6422.78 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.62 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.6533.73 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.6613.84 Safari/537.36",
]

class Main:
	def __init__(self):
		self.running = True

	async def scraper(self,password,str_proxy = None):
		WEBGL_VENDORS = ["Google Inc.", "Intel Inc.", "NVIDIA Corporation", "AMD"]
		WEBGL_RENDERERS = [
			"ANGLE (Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0)",
			"ANGLE (NVIDIA GeForce GTX 1660 Direct3D11 vs_5_0 ps_5_0)",
			"ANGLE (AMD Radeon RX 6600 Direct3D11 vs_5_0 ps_5_0)"
		]
		FONTS = ["Arial", "Verdana", "Times New Roman", "Courier New", "Roboto", "Tahoma"]

		webgl_vendor = random.choice(WEBGL_VENDORS)
		webgl_renderer = random.choice(WEBGL_RENDERERS)
		font_list = random.sample(FONTS, k=3)
		audio_seed = random.randint(100000, 999999)

		# initialize Stealth with Playwright
		try:

			async with Stealth().use_async(async_playwright()) as p:

				# launch headless browser
				proxy_cfg = None
				self.proxies_api = None
				if str_proxy:
					ip, port, user, pwd = str_proxy.split(":")
					proxy_cfg = {
				"server": f"http://{ip}:{port}",
				"username": user,
				"password": pwd
			}

					self.proxies_api = {
				"http": f"http://{user}:{pwd}@{ip}:{port}",
				"https": f"http://{user}:{pwd}@{ip}:{port}",
			}


				print(requests.get("https://icanhazip.com", proxies=self.proxies_api, timeout=30).text)
				browser = await p.chromium.launch(headless=False)
				context = await browser.new_context(user_agent= random.choice(UA_LIST),
										    locale="vi-VN",
    timezone_id="Asia/Ho_Chi_Minh",
	extra_http_headers={
        "accept-language": "vi-VN,vi;q=0.9"
    },
			proxy=proxy_cfg)
				await context.add_init_script(f"""
// ----- MOCK DATA (SAFE) -----
window.__TEST_FINGERPRINT__ = {{
	webgl_vendor: "{webgl_vendor}",
	webgl_renderer: "{webgl_renderer}",
	fonts: {font_list},
	audio_seed: {audio_seed}
}};

// ===== LOCALE / LANGUAGE MOCK (vi-VN) =====
try {{
	Object.defineProperty(navigator, "language", {{
		get: () => "vi-VN"
	}});

	Object.defineProperty(navigator, "languages", {{
		get: () => ["vi-VN", "vi"]
	}});
}} catch(e) {{}}

// html lang
try {{
	document.documentElement.setAttribute("lang", "vi-VN");
}} catch(e) {{}}

// Intl mock (important for FB bloks)
try {{
	const OriginalDateTimeFormat = Intl.DateTimeFormat;
	Intl.DateTimeFormat = function(locale, options) {{
		return new OriginalDateTimeFormat("vi-VN", options);
	}};
}} catch(e) {{}}

// ===== WebGL mock =====
const originalGetParameter = WebGLRenderingContext.prototype.getParameter;
WebGLRenderingContext.prototype.getParameter = function(param) {{
	try {{
		if (param === 37445) return "{webgl_vendor}";
		if (param === 37446) return "{webgl_renderer}";
		return originalGetParameter.call(this, param);
	}} catch(e) {{
		return null;
	}}
}};

// ===== AudioContext mock =====
try {{
	const OriginalAudioContext = window.AudioContext;
	window.AudioContext = function() {{
		const ctx = new OriginalAudioContext();
		ctx.__seed = {audio_seed};
		return ctx;
	}};
}} catch(e) {{}}

// ===== Font mock =====
try {{
	const originalCheck = document.fonts.check;
	document.fonts.check = function(font) {{
		try {{
			return {font_list}.some(f => font.includes(f));
		}} catch(e) {{
			return originalCheck.call(document.fonts, font);
		}}
	}};
}} catch(e) {{}}
""")


				page = await browser.new_page()
				await page.goto("http://www.example.com",timeout=60000)
				await page.goto("https://www.facebook.com/r.php?locale=vi_VN",timeout=60000)
				print("Load oke")

				first_names = ["Nguyễn", "Trần", "Lê", "Phạm", "Đặng", "Bùi", "Đỗ", "Vũ", "Ngô"]
				last_names  = ["Đại", "Hùng", "Nam", "Hải", "Long", "Phúc", "Dũng", "Tuấn"]

				first_name = random.choice(first_names)
				last_name  = random.choice(last_names)
				self.full_name  = f"{first_name} {last_name}"

				# ====== TYPE GIỐNG NGƯỜI ======
				await page.locator("input[name='lastname']").click()
				await page.keyboard.type(first_name, delay=random.randint(150, 350))

				await page.locator("input[name='firstname']").click()
				await page.keyboard.type(last_name, delay=random.randint(130, 350))

				year  = str(random.randint(1985, 2002))
				month = str(random.randint(1, 12))
				day   = str(random.randint(1, 28))

				await page.select_option("select[name='birthday_year']", year)
				await page.select_option("select[name='birthday_month']", month)
				await page.select_option("select[name='birthday_day']", day)

				# Gender male
				await page.locator("input[name='sex'][value='2']").click()

				self.sdt = random.choice([f"0328{random.randint(100000, 999999)}",f"09{random.randint(10000000, 99999999)}"])
				await page.locator("input[name='reg_email__']").click()
				await page.keyboard.type(self.sdt, delay=random.randint(150, 350))

				await page.locator("input[name='reg_passwd__']").click()
				await page.keyboard.type(password, delay=random.randint(150, 350))
				await page.keyboard.press("Enter")

				# ⛔ KHÔNG QUIT – CHỜ SESSION ỔN ĐỊNH
				await asyncio.sleep(20)

				cookies = await page.context.cookies()
				cookie_str = "; ".join([f"{c['name']}={c['value']}" for c in cookies])
				print(cookie_str)

				if "c_user=" not in cookie_str:
					raise Exception("Reg failed – no c_user")

				self.uid = cookie_str.split("c_user=")[1].split(";")[0]

				print(f"UID: {self.uid}")
				print(f"{self.uid}|{self.full_name}|{self.sdt}|{password}")
				with open("accounts.txt", "a", encoding="utf-8") as f:
					f.write(f"{self.uid}|{self.sdt}|{password}|{cookie_str}\n")
				return cookie_str,self.proxies_api
		except Exception as e:
			print("ERROR:", e)
			return None,None
		finally:
			try:
				await browser.close()
			except:
				pass


		
	async def loop(self,proxy):
		"""Loop chính chạy nhiều acc"""
		while self.running:
			pwd = random_password()
			await self.scraper(pwd,proxy)
				
	def stop(self):
		"""STOP CHUẨN – chỉ đặt flag"""
		self.running = False

def random_password(length=8):
	safe_chars = string.ascii_letters + string.digits 
	return ''.join(random.choice(safe_chars) for _ in range(length))

# run the scraper
if __name__ == "__main__":
	bot = Main()
	asyncio.run(bot.loop('103.57.128.248:8901:Yrt8Bduyan:kwLsRyrZ'))