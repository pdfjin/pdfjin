import os
import subprocess
from datetime import datetime

# Configuration
BASE_URL = "https://pdfjin.com"
REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(REPO_ROOT, "frontend")
OUTPUT_FILE = os.path.join(FRONTEND_DIR, "sitemap.xml")
BLOG_OUTPUT_FILE = os.path.join(FRONTEND_DIR, "sitemap-blog.xml")

# Pages to exclude from sitemap
EXCLUDE_PAGES = [
    "auth.html",
    "dashboard.html",
    "dashboard-v2.html",
    "register.html",
    "social-callback.html",
    "checkout.html",
    "blog-admin.html",
    "admin.html",
    "auth-isolated.html",
    "edit-pdf-isolated.html",
    "watermark-pdf-clean.html",
    "word-fix.html",
    "index_restored.html"
]

def generate_sitemaps():
    print(f"Starting sitemaps generation for {BASE_URL}...")
    
    urls = []
    today = datetime.now().strftime("%Y-%m-%d")
    
    def get_file_date(file_path):
        # Use real git commit date so CI/CD checkouts never fake daily lastmod updates
        try:
            rel = os.path.relpath(file_path, REPO_ROOT)
            res = subprocess.run(
                ["git", "log", "-1", "--format=%cs", "--", rel],
                cwd=REPO_ROOT, capture_output=True, text=True, timeout=5
            )
            date_str = res.stdout.strip()
            if date_str:
                return date_str
        except Exception:
            pass
        if os.path.exists(file_path):
            mtime = os.path.getmtime(file_path)
            return datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
        return today

    # 1. Add Homepage
    urls.append({
        "loc": f"{BASE_URL}/",
        "lastmod": get_file_date(os.path.join(FRONTEND_DIR, "index.html")),
        "priority": "1.0"
    })

    # 2. Scan main pages (about, privacy, etc.)
    for file in os.listdir(FRONTEND_DIR):
        if file.endswith(".html") and file not in EXCLUDE_PAGES and file != "index.html":
            file_path = os.path.join(FRONTEND_DIR, file)
            urls.append({
                "loc": f"{BASE_URL}/{file}",
                "lastmod": get_file_date(file_path),
                "priority": "0.8"
            })

    # 3. Scan tool pages
    pages_dir = os.path.join(FRONTEND_DIR, "pages")
    if os.path.exists(pages_dir):
        for file in os.listdir(pages_dir):
            if file.endswith(".html") and file not in EXCLUDE_PAGES:
                priority = "0.9"
                if file.startswith("ai-"):
                    priority = "1.0"
                if file == "blog.html":
                    # Let's put blog.html in the blog sitemap instead, or keep it in both/either. Let's keep in main.
                    pass
                
                file_path = os.path.join(pages_dir, file)
                urls.append({
                    "loc": f"{BASE_URL}/pages/{file}",
                    "lastmod": get_file_date(file_path),
                    "priority": priority
                })

    # 4. Auto-generated AI blog posts are intentionally excluded from sitemap (noindex, follow)

    # 5. Scan FAQ pages
    faq_dir = os.path.join(FRONTEND_DIR, "faq")
    if os.path.exists(faq_dir):
        for file in os.listdir(faq_dir):
            if file.endswith(".html") and file not in EXCLUDE_PAGES:
                file_path = os.path.join(faq_dir, file)
                # Keep .html extension for consistency with other pages
                urls.append({
                    "loc": f"{BASE_URL}/faq/{file}",
                    "lastmod": get_file_date(file_path),
                    "priority": "0.9"
                })

    # 6. Scan Tool Guides Hub & Individual Guides
    guides_dir = os.path.join(FRONTEND_DIR, "guides")
    if os.path.exists(guides_dir):
        hub_path = os.path.join(guides_dir, "index.html")
        if os.path.exists(hub_path):
            urls.append({
                "loc": f"{BASE_URL}/guides/",
                "lastmod": get_file_date(hub_path),
                "priority": "0.95"
            })
        for file in sorted(os.listdir(guides_dir)):
            if file.endswith(".html") and file != "index.html":
                file_path = os.path.join(guides_dir, file)
                urls.append({
                    "loc": f"{BASE_URL}/guides/{file}",
                    "lastmod": get_file_date(file_path),
                    "priority": "0.85"
                })

    # Build XML helper
    def build_xml(url_list, output_path):
        xml_lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        ]
        for url in url_list:
            xml_lines.append("  <url>")
            xml_lines.append(f'    <loc>{url["loc"]}</loc>')
            xml_lines.append(f'    <lastmod>{url["lastmod"]}</lastmod>')
            xml_lines.append(f'    <priority>{url["priority"]}</priority>')
            xml_lines.append("  </url>")
        xml_lines.append("</urlset>")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(xml_lines))
        print(f"Success! Sitemap generated at: {output_path}")
        print(f"Total URLs: {len(url_list)}")

    # Generate main sitemap
    build_xml(urls, OUTPUT_FILE)

if __name__ == "__main__":
    generate_sitemaps()
