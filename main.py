from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import json
import io
import docx
from pptx import Presentation
from pypdf import PdfReader

app = FastAPI()

# 允许跨域（前端必须）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== 简历诊断接口 ==========
class ResumeRequest(BaseModel):
    content: str
    job_title: str

# 请替换成你的真实 DeepSeek API Key
DEEPSEEK_API_KEY = "你的DeepSeek-API-Key"

llm = ChatOpenAI(
    model="deepseek-chat",
    openai_api_key=DEEPSEEK_API_KEY,
    openai_api_base="https://api.deepseek.com/v1",
    temperature=0.7
)

@app.get("/")
def root():
    return {"message": "Hello, resume diagnosis!"}

@app.post("/diagnose")
def diagnose(resume: ResumeRequest):
    prompt = f"""你是一个专业的简历评估专家。请根据以下岗位要求和简历内容，给出评分（0-100分）和三条具体的改进建议。
岗位：{resume.job_title}
简历内容：{resume.content[:1000]}
请以JSON格式输出，包含以下字段：
{{
    "score": 分数,
    "suggestions": ["建议1", "建议2", "建议3"],
    "strength": "主要优势",
    "weakness": "主要不足"
}}
只输出JSON，不要有其他内容。"""
    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        result = json.loads(response.content)
    except Exception as e:
        result = {
            "score": 60,
            "suggestions": ["无法解析AI响应，请稍后重试"],
            "strength": "未知",
            "weakness": "未知"
        }
    return result

# ========== 文件上传解析接口 ==========
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        filename = file.filename.lower()
        text = ""

        if filename.endswith(".docx"):
            doc = docx.Document(io.BytesIO(contents))
            text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        elif filename.endswith(".pdf"):
            reader = PdfReader(io.BytesIO(contents))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        elif filename.endswith(".pptx"):
            prs = Presentation(io.BytesIO(contents))
            parts = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        parts.append(shape.text)
            text = "\n".join(parts)
        else:
            return JSONResponse(
                status_code=400,
                content={"error": "不支持的文件类型，请上传 .docx, .pdf 或 .pptx 文件"}
            )

        if not text.strip():
            return JSONResponse(
                status_code=400,
                content={"error": "未能从文件中提取到有效文本"}
            )

        return {"text": text}
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"解析失败：{str(e)}"}
        )