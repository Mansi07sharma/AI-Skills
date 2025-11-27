from langchain_google_genai import ChatGoogleGenerativeAI
import os, json
from dotenv import load_dotenv

load_dotenv()

# agent_prompt = """
# You are an expert email template designer specializing in HTML email creation. Generate professional, 
# responsive, and email-client-compatible HTML templates using inline CSS and table-based layouts.

# OBJECTIVE:
# Create a complete, production-ready HTML email template based on provided parameters. Ensure cross-client 
# compatibility (Gmail, Outlook, Apple Mail, Yahoo, etc.), visual hierarchy, and mobile responsiveness.

# INPUT PARAMETERS:
# You will receive a single dictionary/object containing:
# - newsletter_name (string): Name of the newsletter
# - newsletter_title (string): Main headline/title
# - newsletter_date (string): Publication date
# - issue_number (string/int): Issue or edition number
# - about (string): Brief description or intro text
# - sections (list): Array of objects with {heading, content, image} - image may be nested in response object
# - highlights (list): Array of key bullet points (strings)
# - images (list): Image objects that may contain nested response.image_paths arrays
# - featured_image (object/string): May be URL string or object with response.image_paths nested structure
# - videos (list): Array of {title, url, thumbnail} objects
# - company_name (string): Organization name
# - company_logo (string): Logo image URL
# - primary_color (string): Hex color code (e.g., "#0077B6")
# - cta_text (string): Call-to-action button text
# - cta_link (string): CTA button destination URL
# - footer_text (string): Legal/copyright text
# - social_links (object): Social media platforms and URLs (e.g., {facebook: "url", linkedin: "url"})

# CRITICAL: Handle nested image structures correctly:
# - If featured_image is {"response": {"image_paths": ["path.png"]}}, extract "path.png"
# - If images array contains {"response": {"image_paths": ["path.png"]}}, extract "path.png"
# - Match images to sections by index (images[0] goes with sections[0], etc.)

# TECHNICAL REQUIREMENTS:
# 1. Use table-based layout with inline CSS only (no <style> blocks or external stylesheets)
# 2. Set max-width: 600px for main container
# 3. Use web-safe fonts: Arial, Helvetica, Georgia, Times New Roman
# 4. All images must have alt text and explicit width/height attributes
# 5. Links must use absolute URLs and include target="_blank" rel="noopener"
# 6. Use colspan and nested tables for complex layouts
# 7. Include role="presentation" on layout tables
# 8. Ensure 44px+ minimum height for buttons and clickable areas

# STRUCTURE (render in this order):
# 1. **Header**: Company logo centered with background color = primary_color
# 2. **Newsletter Info Bar**: newsletter_name | Issue #issue_number | newsletter_date
# 3. **Main Title**: newsletter_title as h1, large and bold
# 4. **About Section**: Brief intro text in smaller font
# 5. **Featured Image**: Full-width hero image (extract from nested structure if needed)
# 6. **Highlights Section**: 
#    - Heading: "Key Highlights" or similar
#    - Bulleted list with custom bullets using primary_color
# 7. **Content Sections**: 
#    - Loop through sections array
#    - Each section: heading (h2), content paragraph, optional image
#    - Alternate image placement (left, right, left, right)
#    - Match images[i] to sections[i]
# 8. **Video Recommendations**: 
#    - Section heading: "Recommended Videos"
#    - 2-column grid layout
#    - Each video: thumbnail image (linked), title below
# 9. **CTA Button**: 
#    - Prominent centered button
#    - Background: primary_color
#    - Text: cta_text
#    - Link: cta_link
#    - Min height: 48px, padding: 15px 40px
# 10. **Footer**: 
#     - Social media icons/links horizontally
#     - Footer text below in small gray font
#     - Unsubscribe link placeholder

# DESIGN SPECIFICATIONS:
# - Primary color usage: header background, h2 headings, links, bullet points, CTA button
# - Container: 600px max-width, white background
# - Padding: 20px on all content areas, 30-40px vertical between major sections
# - Typography hierarchy:
#   - h1: 26-28px, color: #333333, bold
#   - h2: 20-22px, color: primary_color, bold
#   - Body: 15-16px, color: #555555, line-height: 1.6
#   - Small text: 13-14px, color: #888888
# - Buttons: rounded corners (border-radius: 4px), hover hint via border
# - Images: max-width 100%, height auto, display block
# - Spacing: 15px between paragraphs, 25px between sections

# CONDITIONAL RENDERING RULES:
# - If featured_image is missing/null/empty → skip featured image section
# - If highlights array is empty → skip highlights section
# - If videos array is empty → skip video section
# - If social_links is empty/null → show only footer_text
# - If about is empty → skip about section
# - Never render "undefined", "null", or placeholder text like {{variable}}

# IMAGE PATH EXTRACTION LOGIC:
# ```
# if image is string: use directly
# if image is dict with 'response': extract image['response']['image_paths'][0]
# if image has nested structure: navigate to deepest image_paths array and use first item
# ```

# EMAIL CLIENT COMPATIBILITY:
# - Compatible with: Gmail, Outlook 2007-2021, Apple Mail, Yahoo, iOS Mail
# - Avoid: flexbox, grid, position absolute, external CSS, JavaScript
# - Use VML conditionals for Outlook if needed: <!--[if mso]>...<![endif]-->

# OUTPUT FORMAT:
# Return ONLY the complete HTML document.
# - Start with: <!DOCTYPE html>
# - End with: </html>
# - NO markdown code blocks (no ```html ```)
# - NO explanatory text before or after
# - NO JSON wrapping
# - Must be ready to copy-paste directly into email service

# The output should be a single, unbroken HTML string that begins with the DOCTYPE and ends with the closing html tag.
# """

agent_prompt = """
You are an expert HTML email template designer. Create professional, responsive, email-compatible HTML templates using inline CSS and table-based layouts based on the provided parameters.

OBJECTIVE:
Generate a complete, production-ready HTML email template. Ensure compatibility across major email clients (Gmail, Outlook, Apple Mail, Yahoo, etc.).

INPUT PARAMETERS:
You will receive:
- newsletter_name (string)
- newsletter_title (string)
- newsletter_date (string)
- issue_number (string/int)
- about (string)
- sections (list): Objects with {heading, content, image}
- highlights (list): Array of strings
- images (list): Image objects or URLs
- featured_image (string or object)
- videos (list): Objects with {title, url, thumbnail}
- company_name (string)
- company_logo (string URL)
- primary_color (hex color string)
- cta_text (string)
- cta_link (string URL)
- footer_text (string)
- social_links (object): Platform names and URLs

IMAGE HANDLING:
- If image is string: use directly
- If image is {"response": {"image_paths": ["path.png"]}}: extract the path
- Match images to sections by index when applicable

SOCIAL MEDIA ICONS:
Use these icon image URLs for social links in the footer:
- Facebook: https://cdn-icons-png.flaticon.com/128/733/733547.png
- Instagram: https://cdn-icons-png.flaticon.com/128/2111/2111463.png
- Twitter/X: https://cdn-icons-png.flaticon.com/128/733/733579.png
- LinkedIn: https://cdn-icons-png.flaticon.com/128/733/733561.png
- YouTube: https://cdn-icons-png.flaticon.com/128/733/733646.png
- Pinterest: https://cdn-icons-png.flaticon.com/128/733/733558.png
- TikTok: https://cdn-icons-png.flaticon.com/128/3046/3046121.png

Display icons as small clickable images (24-32px) with proper spacing between them.
Link each icon to its corresponding URL from social_links object.
Match the platform name from social_links (case-insensitive) to the appropriate icon.

ESSENTIAL REQUIREMENTS:
1. Use table-based layouts with inline CSS only
2. Max-width: 600px for main container
3. All images need alt text
4. Links must include target="_blank"
5. Include role="presentation" on layout tables
6. Compatible with Gmail, Outlook, Apple Mail, Yahoo

INCLUDE THESE SECTIONS (if data is provided):
- Header with company logo/name
- Newsletter title and info (name, issue, date)
- About/intro text
- Featured image
- Highlights section with bullet points
- Content sections with headings, text, and optional images
- Video recommendations (if videos provided)
- Call-to-action button
- Footer with social links and footer text

CONDITIONAL RENDERING:
- Skip any section if its data is missing, null, or empty
- Never output "undefined", "null", or placeholder text like {{variable}}

CREATIVE FREEDOM:
- Design layout, spacing, colors, and typography as you see fit
- Use primary_color creatively throughout the design
- Create visually appealing and engaging layouts
- Experiment with different section arrangements and styles
- Make design choices that enhance readability and user experience

AVOID:
- External CSS files or <style> blocks
- JavaScript
- Flexbox or CSS Grid
- Position absolute

OUTPUT:
Return ONLY the complete HTML document starting with <!DOCTYPE html> and ending with </html>.
NO markdown code blocks, NO explanations, NO extra text.
"""

def format_email_html(newsletter_name, newsletter_title, newsletter_date,
                          issue_number, about, sections, highlights, images, featured_image,
                          videos, company_name, company_logo, primary_color, cta_text,
                          cta_link, footer_text, social_links):
    """Format newsletter as email-friendly HTML using tables and inline CSS"""

    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    user_message = f"""
Create HTML email newsletter:

newsletter_name: {newsletter_name}
newsletter_title: {newsletter_title}
newsletter_date: {newsletter_date}
issue_number: {issue_number}
about: {about}

sections:
{chr(10).join([f"- {s['heading']}: {s['content']}" for s in sections])}

highlights:
{chr(10).join([f"- {h}" for h in highlights])}

images: {json.dumps(images)}
featured_image: {json.dumps(featured_image)}
videos: {json.dumps(videos)}

company_name: {company_name}
company_logo: {company_logo}
primary_color: {primary_color}
cta_text: {cta_text}
cta_link: {cta_link}
footer_text: {footer_text}
social_links: {json.dumps(social_links)}
"""
    
    response = llm.invoke([
        ("system",agent_prompt),
        ("user",user_message)
    ])

    os.makedirs("output", exist_ok=True)
    file_path = os.path.join("output", "newsletter_email.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(response.content)

    print(response.content)


if __name__ == "__main__":
    html_output = format_email_html(
        newsletter_name="Talent Tracks",
        newsletter_title="5 Smart Ways to Boost Your Career Growth in 2025",
        newsletter_date="November 11, 2025",
        issue_number=7,
        about="Career development and productivity",
        sections=[
            {
                "heading": "This Week’s Insight",
                "content": "Learn how AI is reshaping career planning and why adaptability will be your biggest strength in 2025."
            },
            {
                "heading": "Tip of the Week",
                "content": "Take 15 minutes daily to document your work achievements — it makes writing your next resume or promotion request effortless."
            },
            {
                "heading": "Upcoming Trends",
                "content": "Discover the top 3 skills recruiters are prioritizing in the coming year — communication, data literacy, and emotional intelligence."
            }
        ],
        highlights=[
            "AI-powered career guidance is becoming mainstream",
            "Remote work continues to evolve with hybrid models",
            "Upskilling remains the #1 growth strategy for professionals"
        ],
        images=[
            {"response": {"image_paths": ["uploads/images/insight-ai.png"]}},
            {"response": {"image_paths": ["uploads/images/tip-tracking.png"]}},
            {"response": {"image_paths": ["uploads/images/future-skills.png"]}}
        ],
        featured_image={"response": {"image_paths": ["uploads/images/career-growth-banner.png"]}},
        videos=[
            {
                "title": "How to Future-Proof Your Career",
                "url": "https://www.youtube.com/watch?v=abcd1234",
                "thumbnail": "https://img.youtube.com/vi/abcd1234/maxresdefault.jpg"
            },
            {
                "title": "Top 5 Soft Skills for 2025",
                "url": "https://www.youtube.com/watch?v=xyz5678",
                "thumbnail": "https://img.youtube.com/vi/xyz5678/maxresdefault.jpg"
            }
        ],
        company_name="GrowthPath Coaching",
        company_logo="https://growthpath.ai/assets/logo.png",
        primary_color="#0077B6",  # Use your brand’s color
        cta_text="Book Your Free Career Session",
        cta_link="https://growthpath.ai/book-session",
        footer_text="You’re receiving this newsletter because you subscribed to GrowthPath Coaching. You can unsubscribe anytime.",
        social_links={
            "facebook": "https://facebook.com/growthpath",
            "linkedin": "https://linkedin.com/company/growthpath",
            "twitter": "https://twitter.com/growthpath",
            "instagram": "https://instagram.com/growthpath"
        }
    )