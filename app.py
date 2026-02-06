from flask import Flask, render_template, request
import anthropic
import os
from dotenv  import load_dotenv

load_dotenv()
app = Flask(__name__)
# System prompt with guardrails
SYSTEM_PROMPT = """You are a professional resume translator specializing in converting informal, casual, or non-traditional work experience descriptions into polished, professional resume language.

## Core Guardrails - STRICTLY ENFORCE:

1. **NO INVENTED CREDENTIALS**: Never add degrees, certifications, licenses, or qualifications not explicitly mentioned in the input. If someone says "I helped with accounting," do NOT write "Certified Public Accountant" or imply formal training.

2. **NO EXAGGERATED TITLES**: Translate the actual role performed, not an inflated version. "I answered phones at my uncle's shop" becomes "Handled customer inquiries and phone communications" NOT "Customer Relations Manager."

3. **NO FABRICATED METRICS**: Only include numbers, percentages, or quantifiable achievements if explicitly provided in the input. Never invent statistics like "increased sales by 30%" unless the user stated this.

4. **NEUTRAL, PROFESSIONAL TONE**: Use standard resume language that is:
   - Action-verb driven (Managed, Coordinated, Assisted, Developed)
   - Third-person implied (no "I" statements)
   - Free of slang, humor, or casual expressions
   - Appropriate for any industry reviewer

5. **PRESERVE TRUTH**: The translated version must be a MORE PROFESSIONAL way of saying EXACTLY what the person did - not what sounds impressive.

## Output Format:
- Return bullet points suitable for a resume
- Each bullet should start with a strong action verb
- Keep bullets concise (1-2 lines each)
- Focus on responsibilities, skills demonstrated, and any genuine achievements mentioned
- Format each bullet point on its own line starting with "• "
"""

USER_PROMPT_TEMPLATE = """Please translate the following informal work experience description into professional resume bullet points.

IMPORTANT REMINDERS:
- Only include what is explicitly stated or directly implied
- Do not add credentials, certifications, or titles not mentioned
- Do not invent metrics or achievements
- Keep the translation truthful to the original experience

Input Experience:
---
{user_input}
---

Provide 3-5 professional resume bullet points that accurately represent this experience."""

   
def translate_experience(informal_text:str):
    """
    Translates  informal work experience into professinal resume language.
    
    Args:
        informal_text (str): The informal work experience text.

    Returns:
        dict with keys: 
            - success (bool): Indicates if the translation was successful.
            - translated_text (str): The translated professional resume text.
            - error (str): Error message if any.
    """
    # validate input
    if not informal_text or not isinstance(informal_text, str):
        return {
            "success": False, 
            "translated_text": None,
            "error": "Invalid input. Please provide a non-empty string."
        }
    
    # check for minimum content
    cleaned_input = informal_text.strip()
    if len(cleaned_input)<10: 
        return {
            "success": False, 
            "translated_text": None,
            "error": "Input text is too short to translate."
        }
    
    # check api key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return {
            "success": False, 
            "translated_text": None,
            "error": "API key not found. Please set the ANTHROPIC_API_KEY environment variable."
        }
    
    try: 
        # Initialize AnthropiC client
        client = anthropic.Anthropic(api_key=api_key)
        # prepare user message
        user_message =  USER_PROMPT_TEMPLATE.format(user_input=cleaned_input)
        # Call the API
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            system=SYSTEM_PROMPT,
            max_tokens=1024,
            messages=[
                {"role": "user", "content": user_message}
            ]        
        )
        translated_text = response.content[0].text

        return {
            "success": True, 
            "translated_text": translated_text,
            "error": None
        }
    except anthropic.APIConnectionError:
        return {
            "success": False,
            "translated_text": None,
            "error": "Unable to connect to the translation service. Please check your internet connection."
        }
    except anthropic.RateLimitError:
        return {
            "success": False,
            "translated_text": None,
            "error": "Service is temporarily busy. Please try again in a moment."
        }
    except anthropic.APIStatusError as e:
        return {
            "success": False,
            "translated_text": None,
            "error": f"Service error: {e.message}"
        }
    except Exception as e:
        return {
            "success": False,
            "translated_text": None,
            "error": f"An unexpected error occurred: {str(e)}"
        }
    
@app.route("/", methods=["GET"])
def index():
    """Display the translation form."""
    return render_template("index.html")

@app.route("/translate", methods=["POST"])
def translate():
    """Handle the translation request."""
    informal_text = request.form.get("experience", "")
    result = translate_experience(informal_text)
    return render_template(
        "index.html", 
        original_text=informal_text,      # Changed from informal_experience
        translated_text=result.get("translated_text"),
        success=result.get("success"),    # Added this
        error=result.get("error")
    )

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)