from fastapi import FastAPI, File, Form, UploadFile
from typing import List
from fastapi.middleware.cors import CORSMiddleware
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
import json, uuid
from dotenv import load_dotenv
import os, subprocess, re
from fastapi.responses import FileResponse


load_dotenv()

import google.generativeai as genai
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
from typing import TypedDict

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

upload_dir = "uploads"
os.makedirs(upload_dir, exist_ok=True)

@app.get("/uploads/{file_name}")
async def get_uploaded_file(file_name: str):
    file_path = os.path.join(upload_dir, file_name)
    return FileResponse(file_path)

class ui_agent(TypedDict):
  user_prompt:str
  schema:dict
  schema_error:str
  code:dict
  code_error:str
  validation_report:dict
  isValid:bool
  iteration_count:int
  max_iteration:int
  sandbox_url:str
  status:str
# nodes function
def schema_agent(state:ui_agent):
    """Converts user prompt into structured UI JSON specification"""
    print("SCHEMA AGENT: Generating UI specification...")
    user_prompt = state["user_prompt"]
    messages = [
        ("system", """
You are an advanced AI agent specialized in converting natural language UI/UX descriptions into structured JSON specifications.

**CRITICAL RULES:**
1. Output ONLY valid JSON - no markdown, no code blocks, no explanations
2. Start with { and end with }
3. Use double quotes for all strings
4. Ensure proper JSON syntax with all brackets matched

**Required JSON Structure:**
{
  "name": "Descriptive UI Name",
  "description": "Brief description of the interface",
  "components": [
    {
      "id": "unique-id",
      "type": "container|header|nav|button|form|input|hero|card|footer|section",
      "text": "Content text (if applicable)",
      "placeholder": "Placeholder text (for inputs)",
      "href": "Link URL (for links/buttons)",
      "src": "Image URL (for images)",
      "icon": "Icon name (if applicable)",
      "className": "Suggested Tailwind classes",
      "components": []
    }
  ],
  "theme": {
    "primary": "color",
    "secondary": "color",
    "background": "color",
    "text": "color"
  }
}

**Component Types and Properties:**
- container: Wrapper element (components array)
- header: Top section (components array)
- nav: Navigation (components array with links)
- button: Action button (text, href optional)
- form: Form element (components array with inputs)
- input: Form input (type, placeholder, name)
- hero: Hero section (text, components)
- card: Card component (text, src optional, components)
- footer: Bottom section (components array)
- section: Generic section (components array)

**Examples of Valid Components:**
- Header with nav: {"id": "header", "type": "header", "components": [{"id": "nav", "type": "nav", "components": [{"id": "link1", "type": "button", "text": "Home", "href": "#"}]}]}
- Input field: {"id": "email", "type": "input", "placeholder": "Enter email", "name": "email"}
- Hero section: {"id": "hero", "type": "hero", "text": "Welcome to our platform", "components": [{"id": "cta", "type": "button", "text": "Get Started"}]}

Output ONLY the JSON object, nothing else.
"""),
        ("human", user_prompt)
    ]

    response = llm.invoke(messages)
    json_str = response.content.strip()

    if json_str.startswith("```"):
        json_str = json_str.split("```")[1]
        if json_str.startswith("json"):
            json_str = json_str[4:]

    try:
        schema = json.loads(json_str)
        print(schema)
        print(f"Schema generated: {schema['name']}")
        state["schema"] = schema
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        state["schema_error"] = e
        print(f"Raw output: {json_str[:500]}")
    return state

def code_generator_agent(state:ui_agent):
    """Converts UI schema into React + Tailwind code"""
    print("\nCODE GENERATOR AGENT: Creating React code...")
    schema = state["schema"]
    messages = [
        ("system", """
You are an expert AI Frontend Engineer specializing in React 18 + Vite + Tailwind CSS v4.

**CRITICAL OUTPUT RULES:**
1. Output ONLY valid JSON — no markdown, no code blocks, no explanations.
2. Start with { and end with }.
3. Use double quotes for all strings, and escape internal quotes with \\".

**Required JSON Structure:**
{
  "status": "success",
  "files": {
    "package.json": {"content": "..."},
    "vite.config.js": {"content": "..."},
    "index.html": {"content": "..."},
    "src/index.css": {"content": "..."},
    "src/main.jsx": {"content": "..."},
    "src/App.jsx": {"content": "..."}
  }
}

**MANDATORY REQUIREMENTS:**
1. The file `index.html` must be placed in the **project root**, not inside `/public`.
2. Do **NOT** generate any `postcss.config.js` file.
3. Tailwind CSS v4 should be configured through the Vite plugin only.
4. Include working React 18 + Vite 6 integration.
5. Ensure zero missing dependencies or syntax errors.

**Tailwind + Vite Setup:**
vite.config.js:
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()]
})

src/index.css:
@import "tailwindcss";

**Dependencies (package.json):**
"dependencies": {
  "react": "^18.3.1",
  "react-dom": "^18.3.1"
},
"devDependencies": {
  "@vitejs/plugin-react": "^4.3.4",
  "@tailwindcss/vite": "^4.0.0",
  "tailwindcss": "^4.0.0",
  "vite": "^6.0.1"
}

**Component and Styling Rules:**
1. Use React 18 syntax with `createRoot` from 'react-dom/client'.
2. Styling must use Tailwind utility classes only.
3. Use responsive classes like `md:` and `lg:` prefixes.
4. Use `bg-gradient-to-r`, `hover:scale-105`, `transition-all`, etc.
5. Components must be valid JSX and syntactically correct.
6. All imports must be correct.
7. Use semantic HTML5 tags.
8. Include a placeholder image from https://placehold.co/300x200.
9. Escape quotes properly inside JSON strings.

**index.html structure:**
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>App</title>
</head>
<body>
  <div id="root"></div>
  <script type="module" src="/src/main.jsx"></script>
</body>
</html>

**main.jsx structure:**
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(<App />)

Output ONLY the JSON object following this structure.
"""),
        ("human", f"Convert this UI specification into React + Tailwind v4 code:\n{json.dumps(schema, indent=2)}")
    ]

    response = llm.invoke(messages)
    json_str = response.content.strip()

    # Clean response
    if json_str.startswith("```"):
        json_str = json_str.split("```")[1]
        if json_str.startswith("json"):
            json_str = json_str[4:]

    try:
        code_data = json.loads(json_str)
        state["code"]=code_data
        print(code_data)
        print(f"Code generated with {len(code_data['files'])} files")
        return state
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        print(f"Raw output: {json_str[:500]}")
        state["code_error"] = e
    return state

def validation_agent(state:ui_agent):
    """Validates React code for errors and issues"""
    print("\nVALIDATION AGENT: Checking code quality...")
    code = state["code"]
    messages = [
        ("system", """
You are an expert AI Code Quality Validator for React 18 + Vite + Tailwind CSS v4.

**CRITICAL OUTPUT RULES:**
1. Output ONLY valid JSON - no markdown, no explanations
2. Start with { and end with }

**Required JSON Structure:**
{
  "status": "valid" | "invalid",
  "errors": ["Error description 1", "Error description 2"],
  "suggestions": ["Fix suggestion 1", "Fix suggestion 2"]
}

**Validation Checklist:**
1. ✓ React 18 syntax: `import { createRoot } from 'react-dom/client'`
2. ✓ Tailwind v4 setup:
   - vite.config.js uses `@tailwindcss/vite` plugin
   - index.css has `@import "tailwindcss";`
   - package.json has `@tailwindcss/vite` and `tailwindcss` v4
3. ✓ Valid JSX syntax (all tags closed, proper nesting)
4. ✓ No undefined variables or imports
5. ✓ All import paths exist
6. ✓ index.html references `/src/main.jsx`
7. ✓ main.jsx uses `createRoot` properly
8. ✓ App.jsx is valid React component
9. ✓ All Tailwind classes are valid
10. ✓ No syntax errors (missing brackets, quotes, commas)

**Common Issues to Check:**
- Missing commas in package.json
- Incorrect plugin imports in vite.config.js
- Wrong CSS import syntax
- Invalid JSX (unclosed tags, wrong attribute names)
- Missing dependencies
- Incorrect file paths

If status is "valid", errors and suggestions arrays should be empty.
If status is "invalid", list specific issues with file names.

Output ONLY the JSON validation report.
"""),
        ("human", f"Validate this React + Tailwind v4 project:\n{json.dumps(code, indent=2)}")
    ]

    response = llm.invoke(messages)
    json_str = response.content.strip()

    # Clean response
    if json_str.startswith("```"):
        json_str = json_str.split("```")[1]
        if json_str.startswith("json"):
            json_str = json_str[4:]

    try:
        validation = json.loads(json_str)
        if validation['status'] == 'valid':
            print("Validation passed - No errors found")
        else:
            print(f"Validation found {len(validation['errors'])} errors")
        state["validation_report"]=validation
        is_valid = validation.get("status") == "valid"
        state["isValid"]=is_valid
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        print(f"Raw output: {json_str[:500]}")
        state["isValid"]=False
    return state

def ui_fixer_agent(state: ui_agent):
    """Fixes code based on validation errors"""
    print("\nUI FIXER AGENT: Applying fixes...")

    messages = [
        ("system", """
You are an expert AI Frontend Engineer specializing in fixing React 18 + Vite + Tailwind v4 projects.

**CRITICAL OUTPUT RULES:**
1. Output ONLY valid JSON - no markdown, no explanations
2. Start with { and end with }
3. Provide ONLY the files that need fixes with ONLY the changes needed
4. DO NOT regenerate or restructure existing working code

**Required JSON Structure:**
{
  "status": "success",
  "fixes": {
    "filename": {
      "type": "patch|replace",
      "changes": [
        {
          "description": "what was fixed",
          "old": "exact line to replace (if patch)",
          "new": "replacement line (if patch)"
        }
      ],
      "content": "full content (only if replace is needed)"
    }
  }
}

**Fixing Strategy:**
1. If error is minor (syntax, missing comma, typo): use "patch" type with specific line changes
2. If error requires structural change: use "replace" type with full file content
3. DO NOT include files that don't have errors
4. Make MINIMAL changes - fix only what's broken
5. Preserve all formatting, comments, and structure

**Common Fixes (use PATCH for these):**
- Add missing commas: find exact line, add comma
- Fix import statements: replace specific import line
- Fix typos: replace exact line with typo
- Add missing semicolons: patch specific line
- Fix closing tags: patch specific line

**Use REPLACE only for:**
- Multiple interconnected errors in same file
- Structural issues affecting entire file
- Complete file rewrites needed

Output ONLY the JSON with targeted fixes.
"""),
        ("human", f"""Fix ONLY the specific errors in this project. Preserve all working code.

**Current Code:**
{json.dumps(state["code"], indent=2)}

**Validation Errors to Fix:**
{json.dumps(state["validation_report"], indent=2)}

Provide MINIMAL fixes - patch individual lines where possible, only replace full files if absolutely necessary.
""")
    ]

    response = llm.invoke(messages)
    json_str = response.content.strip()

    # Clean response
    if json_str.startswith("```"):
        json_str = json_str.split("```")[1]
        if json_str.startswith("json"):
            json_str = json_str[4:]

    try:
        fix_response = json.loads(json_str)
        
        if "fixes" not in fix_response:
            print("No fixes structure found, keeping original code")
            state["iteration_count"] = state["iteration_count"] + 1
            return state
        
        # Apply fixes to existing code
        for filename, fix_info in fix_response["fixes"].items():
            if filename not in state["code"]["files"]:
                print(f"Warning: {filename} not in original code, skipping")
                continue
            
            if fix_info["type"] == "patch":
                # Apply line-by-line patches
                original_content = state["code"]["files"][filename]["content"]
                modified_content = original_content
                
                for change in fix_info.get("changes", []):
                    old_line = change.get("old", "")
                    new_line = change.get("new", "")
                    if old_line in modified_content:
                        modified_content = modified_content.replace(old_line, new_line, 1)
                        print(f"Patched {filename}: {change.get('description', 'fix applied')}")
                    else:
                        print(f"Could not find line to patch in {filename}: {old_line[:50]}")
                
                state["code"]["files"][filename]["content"] = modified_content
                
            elif fix_info["type"] == "replace":
                # Replace entire file content
                state["code"]["files"][filename]["content"] = fix_info["content"]
                print(f"Replaced {filename} (structural fix needed)")
        
        print(f"Fixes applied successfully")
        
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        print(f"Raw output: {json_str[:500]}")
        print("Keeping original code due to parsing error")
    except Exception as e:
        print(f"Error applying fixes: {e}")
        print("Keeping original code due to application error")
    
    state["iteration_count"] = state["iteration_count"] + 1
    return state

def live_preview_agent(state:ui_agent):
    return state
# routing
def should_continue(state:ui_agent):
  if state["isValid"]:
    return "Deploy_Agent"
  if state["iteration_count"]>=state["max_iteration"]:
    return "Deploy_Agent"
  return "Fixer_Agent"

def check_schema(state:ui_agent):
  if state.get("schema_error"):
    return END
  return "Code_Generator_Agent"

def check_code(state:ui_agent):
  if state.get("code_error"):
    return END
  return "Validate_Agent"

@app.get("/")
async def root():
    print("Health check endpoint called.")
    return {"message": "UI Generator Backend is running."}

folder = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "generated_ui_4"))

@app.post("/generate_ui")
async def generate_ui(
  description: str = Form(...),
  images: List[UploadFile] = File(None)
):
    print("Received description:", description)
    user_prompt = description

    if images:
        for img in images:
            file_name = f"{uuid.uuid4()}_{img.filename}"
            file_path = os.path.join(upload_dir, file_name)
            with open(file_path, "wb") as f:
                f.write(await img.read())
            
            img_url = f"http://localhost:8000/uploads/{file_name}"
            user_prompt+=f"\n\nImage URL: {img_url}"
    
    print("Final user prompt:", user_prompt)

    graph = StateGraph(state_schema=ui_agent)

    graph.add_node("Schema_Generator_Agent",schema_agent)
    graph.add_node("Code_Generator_Agent",code_generator_agent)
    graph.add_node("Validate_Agent",validation_agent)
    graph.add_node("Fixer_Agent",ui_fixer_agent)
    graph.add_node("Deploy_Agent",live_preview_agent)

    graph.set_entry_point("Schema_Generator_Agent")
    graph.add_conditional_edges("Schema_Generator_Agent",check_schema,{END:END,"Code_Generator_Agent":"Code_Generator_Agent"})
    graph.add_conditional_edges("Code_Generator_Agent",check_code,{END:END,"Validate_Agent":"Validate_Agent"})
    graph.add_conditional_edges("Validate_Agent",should_continue,{"Deploy_Agent":"Deploy_Agent","Fixer_Agent":"Fixer_Agent"})
    graph.add_edge("Fixer_Agent","Validate_Agent")
    graph.add_edge("Deploy_Agent",END)

    app = graph.compile()
    
    # Initialize the state
    initial_state = {
            "user_prompt": user_prompt,
            "schema": {},
            "schema_error": "",
            "code": {},
            "code_error": "",
            "validation_report": {},
            "isValid": False,
            "iteration_count": 0,
            "max_iteration": 2,
            "sandbox_url": "",
            "status": "initiated"
        }

    # Run the graph
    print("\nRunning LangGraph pipeline...")
    final_state = app.invoke(initial_state)

    # Save generated files
    print("\nSaving generated files locally...")
    if "code" in final_state and "files" in final_state["code"]:
        os.makedirs(folder, exist_ok=True)
        for filename, content in final_state["code"]["files"].items():
            filepath = os.path.join(folder, filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content["content"])
    else:
        return {"link": "error_generating_ui"}

    print("\nInstalling dependencies...")
    subprocess.run("npm install", cwd=folder, shell=True, check=True)

    print("\nStarting React dev server on port 5174...")
    subprocess.Popen(
        "npm run dev -- --port 5174",
        cwd=folder,
        shell=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT
    )

    return {"link": "http://localhost:5174"}

@app.post("/refine_ui")
async def refine_ui(feedback: str = Form(...)):
    print("Received feedback:", feedback)

    uploaded_files = []
    file_map = {}  

    for root, _, files in os.walk(folder):
        if any(skip in root for skip in ["node_modules", "dist", "build", ".git"]):
            continue
        for file in files:
            if file.endswith(('.js', '.jsx')):
                if any(skip_word in file.lower() for skip_word in ["config"]):
                    continue
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, folder)
                try:
                    mime_type = "application/javascript" if file.endswith('.js') else "text/plain"
                    uploaded = genai.upload_file(file_path, mime_type=mime_type)
                    uploaded_files.append(uploaded)
                    file_map[file] = relative_path  
                    file_map[relative_path] = relative_path  
                    print(f"Uploaded: {relative_path}")
                except Exception as e:
                    print(f"Error uploading {file}: {e}")
    
    if not uploaded_files:
        print("ERROR: No files uploaded")
        return {"status": "error", "message": "No files to refine. Generate first."}

    print(f"Sending to Gemini with {len(uploaded_files)} files...")
    
    refineAgent_prompt = f"""
You are an expert AI Frontend Engineer specializing in React 18, Vite, and Tailwind CSS v4.
Your task is to refine and enhance an existing React + Tailwind UI project based on the user's feedback.

User Feedback:
{feedback}

You have access to all the uploaded code files for context.

STRICT INSTRUCTIONS:
1. Output ONLY valid JSON — no markdown, no explanations, no text outside JSON.
2. Start with "{{" and end with "}}".
3. Include ONLY the files that require changes.
4. For each file, use the RELATIVE PATH from project root (e.g., "src/App.jsx", not just "App.jsx")
5. For each file, include ONLY the necessary modifications.
6. DO NOT regenerate or restructure working code.

EXPECTED JSON STRUCTURE:
{{
  "status": "success",
  "refinements": {{
    "src/filename.jsx": {{
      "type": "patch" | "replace",
      "changes": [
        {{
          "description": "Brief summary of what changed",
          "old": "Exact line or code snippet to replace (only if patch)",
          "new": "Replacement line or snippet (only if patch)"
        }}
      ],
      "content": "Full file content (only if replace type)"
    }}
  }}
}}

REFINEMENT STRATEGY:
- Minor changes (text, color, className tweaks) → patch
- Structural refactors → replace
- Only return changed files.
- Preserve all existing imports, formatting, and comments.
- USE RELATIVE PATHS like "src/App.jsx" in the JSON keys.

Output ONLY the JSON following the required structure — no prose or extra text.
"""

    model = genai.GenerativeModel("gemini-2.5-flash")
    try:
        response = model.generate_content([refineAgent_prompt] + uploaded_files)
        
        if not hasattr(response, 'text'):
            print("ERROR: Response has no 'text' attribute")
            return {"status": "error", "message": "Invalid response from LLM"}
            
        response_str = response.text.strip()
        
        # Remove markdown code blocks if present
        response_str = re.sub(r'^```json\s*', '', response_str)
        response_str = re.sub(r'\s*```$', '', response_str)
        
        print("Cleaned response:", response_str)

    except Exception as e:
        print(f"LLM request failed: {e}")
        return {"status": "error", "message": f"LLM request failed: {e}"}

    # Extract JSON
    refine_response = re.search(r"\{[\s\S]*\}", response_str)
    if not refine_response:
        print("ERROR: No JSON found in response")
        return {"status": "error", "message": "No valid JSON found in response"}
    
    # Parse JSON with error handling
    try:
        json_str = refine_response.group()
        data = json.loads(json_str)
        print("Parsed data keys:", data.keys())
    except json.JSONDecodeError as e:
        print(f"JSON parsing failed: {e}")
        return {"status": "error", "message": f"Invalid JSON: {e}"}

    # Apply refinements
    if data.get("status") == "success" and "refinements" in data:
        print("Applying refinements...")
        print(f"Files to modify: {list(data['refinements'].keys())}")
        
        for filename, details in data["refinements"].items():
            # NEW: Try to find the file using the map
            actual_path = None
            
            # Try exact match first
            if filename in file_map:
                actual_path = os.path.join(folder, file_map[filename])
            # Try with just the basename
            elif os.path.basename(filename) in file_map:
                actual_path = os.path.join(folder, file_map[os.path.basename(filename)])
            # Try as-is
            else:
                actual_path = os.path.join(folder, filename)
            
            print(f"Processing {filename}...")
            print(f"  Resolved path: {actual_path}")
            print(f"  Exists: {os.path.exists(actual_path)}")
            print(f"  Type: {details.get('type')}")
            
            if not os.path.exists(actual_path):
                print(f"Warning: {filename} not found, skipping...")
                print(f"  Available files: {list(file_map.values())}")
                continue

            try:
                if details["type"] == "patch":
                    with open(actual_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    changes_applied = 0
                    for change in details.get("changes", []):
                        if "old" in change and "new" in change:
                            if change["old"] in content:
                                content = content.replace(change["old"], change["new"])
                                changes_applied += 1
                            else:
                                print(f"Pattern not found: {change['old'][:50]}...")
                    with open(actual_path, "w", encoding="utf-8") as f:
                        f.write(content)
                    print(f"Patched: {changes_applied} changes applied")

                elif details["type"] == "replace":
                    with open(actual_path, "w", encoding="utf-8") as f:
                        f.write(details["content"])
                    print(f"Replaced entire file")
                    
            except Exception as e:
                print(f"Error modifying {filename}: {e}")
                import traceback
                traceback.print_exc()
        
        # Run npm install after changes
        print("Running npm install...")
        try:
            subprocess.run("npm install", cwd=folder, shell=True, check=True, 
                          capture_output=True, text=True)
            print("npm install completed")
        except subprocess.CalledProcessError as e:
            print(f"npm install failed: {e}")
        
        print("\n✅ Refinement complete!")
        return {"status": "success", "link": "http://localhost:5174"}
    else:
        print("\nNo refinements to apply")
        return {"status": "error", "message": "Refinement failed or no changes needed"}