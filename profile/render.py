import base64
import json
import os
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "profile" / "cards"
README_PATH = ROOT / "README.md"
FALLBACK_PATH = ROOT / "profile" / "credly_fallback.json"


def load_font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def make_card(filename: str, title: str, subtitle: str, accent: str = "#f78166", size=(900, 160)):
    w, h = size
    img = Image.new("RGBA", (w, h), "#0d1117")
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([2, 2, w - 2, h - 2], radius=16, fill="#0d1117", outline="#30363d", width=2)
    draw.rounded_rectangle([2, 2, w - 2, 44], radius=16, fill="#161b22")
    draw.rectangle([2, 26, w - 2, 44], fill="#161b22")
    draw.ellipse([18, 15, 30, 27], fill=accent)

    title_font = load_font(24, bold=True)
    sub_font = load_font(15, bold=False)
    tag_font = load_font(12, bold=True)

    draw.text((40, 12), "MADHANRAM102 // LIVE PROFILE", font=tag_font, fill="#8b949e")
    draw.text((28, 60), title, font=title_font, fill="#f0f6fc")
    draw.text((28, 98), subtitle, font=sub_font, fill="#9ba3b4")

    png_path = CARDS_DIR / (Path(filename).stem + ".png")
    svg_path = CARDS_DIR / filename
    img.save(png_path, format="PNG")
    b64 = base64.b64encode(png_path.read_bytes()).decode("ascii")
    png_path.unlink(missing_ok=True)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <image width="{w}" height="{h}" href="data:image/png;base64,{b64}" />
</svg>
'''
    svg_path.write_text(svg, encoding="utf-8")


def sync_credly_section():
    if not FALLBACK_PATH.exists():
        FALLBACK_PATH.write_text(json.dumps({"badges": []}, indent=2), encoding="utf-8")

    data = json.loads(FALLBACK_PATH.read_text(encoding="utf-8"))
    badges = data.get("badges", [])

    if not README_PATH.exists():
        return

    readme = README_PATH.read_text(encoding="utf-8")
    readme = re.sub(
        r"<!--CREDLY_COUNT-->.*?<!--/CREDLY_COUNT-->",
        f"<!--CREDLY_COUNT-->{len(badges)}<!--/CREDLY_COUNT-->",
        readme,
        flags=re.DOTALL,
    )

    if badges:
        rows = ["| # | Verified Digital Badge | Issuer | Issued | Verify |", "|:-:|:---|:---|:---|:---|"]
        for idx, b in enumerate(badges, 1):
            name = b.get("name", "Badge")
            issuer = b.get("issuer", "")
            issued = b.get("issued", "")
            url = b.get("url", "")
            verify_cell = f"[Verify Badge ↗]({url})" if url else "—"
            rows.append(f"| {idx} | **{name}** | {issuer} | {issued} | {verify_cell} |")
        table_md = "\n".join(rows)
    else:
        table_md = "_Credly badges sync ready — add entries to `profile/credly_fallback.json`._"

    readme = re.sub(
        r"<!--CREDLY_TABLE_START-->.*?<!--CREDLY_TABLE_END-->",
        f"<!--CREDLY_TABLE_START-->\n\n{table_md}\n\n<!--CREDLY_TABLE_END-->",
        readme,
        flags=re.DOTALL,
    )
    README_PATH.write_text(readme, encoding="utf-8")


def main():
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    owner = os.getenv("GITHUB_REPOSITORY_OWNER", "Madhanram102")

    cards = [
        ("01-header.svg", "Madhanram M", "Backend & Infrastructure Engineer  |  AI/ML & IoT", "#f78166", (1000, 160)),
        ("02-about.svg", "About Madhanram M", "ECE @ VSB  ·  Java, MySQL, Python, Deep Learning, NLP & IoT", "#3fb950", (1000, 150)),
        ("03-stack.svg", "Core Tech Stack", "Java · MySQL · Python · PyTorch · TensorFlow · Git · Linux", "#79c0ff", (1000, 150)),
        ("04-stats.svg", f"@{owner} Stats", "Automated daily profile card pipeline active", "#f78166", (520, 155)),
        ("04-languages.svg", "Top Languages", "Python · Java · SQL · Shell", "#a371f7", (520, 155)),
        ("05-streak.svg", "Contribution Streak", "Consistent commits & project builds", "#f78166", (1000, 145)),
        ("06-contributions.svg", "Contribution Matrix", "Daily engineering activity & workflow sync", "#3fb950", (1000, 155)),
        ("07-activity-apr.svg", "Activity Trend", "Backend systems, ML experiments & IoT hardware", "#79c0ff", (1000, 150)),
        ("08-trophies.svg", "Milestones", "Internships, certifications & full-stack builds", "#f78166", (1000, 145)),
        ("09-credly-badges.svg", "Verified Credentials", "Synced via profile/credly_fallback.json", "#a371f7", (1000, 145)),
        ("09-achievements.svg", "Engineering Highlights", "ExpenseIQ · Footstep Power Generation · SkyPark iTech", "#3fb950", (1000, 145)),
        ("10-internships.svg", "Experience & Training", "Robotics & IoT Trainee @ SkyPark iTech  |  AI/ML & Data Science", "#f78166", (1000, 150)),
        ("11-repo-1.svg", "ExpenseIQ", "Java Servlets + JSP + MySQL Smart Expense Tracker", "#f78166", (520, 145)),
        ("11-repo-2.svg", "Footstep Power Gen", "Piezoelectric Energy Harvesting for Low-Power IoT", "#3fb950", (520, 145)),
        ("11-repo-3.svg", "AI & ML Pipelines", "Deep Learning, NLP & Data-Driven Applications", "#79c0ff", (520, 145)),
        ("11-repo-4.svg", "Embedded & IoT", "Sensors, Automation & Hardware Prototyping", "#a371f7", (520, 145)),
        ("12-link-1-email.svg", "Email", "Connect", "#f78166", (220, 110)),
        ("12-link-2-linkedin.svg", "LinkedIn", "Profile", "#79c0ff", (220, 110)),
        ("12-link-3-coursera.svg", "Courses", "Certs", "#3fb950", (220, 110)),
        ("12-link-4-portfolio.svg", "Portfolio", "Work", "#a371f7", (220, 110)),
        ("12-link-5-credentials.svg", "Vault", "Records", "#f78166", (220, 110)),
        ("12-link-6-credly.svg", "Credly", "Badges", "#3fb950", (220, 110)),
        ("12-link-7-huggingface.svg", "HF Hub", "Models", "#79c0ff", (220, 110)),
        ("12-footer.svg", "Thanks for stopping by!", "Madhanram M  ·  Rameswaram, Tamil Nadu, India", "#f78166", (1000, 135)),
    ]

    for args in cards:
        make_card(*args)

    sync_credly_section()


if __name__ == "__main__":
    main()
