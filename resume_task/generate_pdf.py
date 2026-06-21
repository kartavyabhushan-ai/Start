import os
from playwright.sync_api import sync_playwright

def generate_pdf():
    html_path = os.path.abspath("resume_task/resume.html")
    pdf_path = os.path.abspath("resume_task/resume.pdf")
    file_url = f"file://{html_path}"

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(file_url)
        # Wait for the image to load
        page.wait_for_load_state('networkidle')

        # We want to simulate print media type for proper CSS application
        page.emulate_media(media="print")

        page.pdf(path=pdf_path, format="A4", print_background=True)
        browser.close()
        print(f"PDF generated at: {pdf_path}")

if __name__ == "__main__":
    generate_pdf()
