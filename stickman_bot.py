import os
import json
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

OUTPUT_DIR = "stickman_scripts"
HISTORY_FILE = "history_stickman.json"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_history() -> list:
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_history(history: list):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def generate_stickman_episode(theme: str = "ดราม่าสังคม/ที่ทำงาน แง่คิดกฎแห่งกรรม"):
    history = load_history()
    past_titles = [item.get("title", "") for item in history[-20:]]
    past_chars = [c for item in history[-10:] for c in item.get("character_names", [])]

    system_instruction = (
        "คุณคือผู้กำกับและนักเขียนบทการ์ตูน Stickman 2D แนวดราม่า/สังคม มืออาชีพ "
        "ที่เชี่ยวชาญการสร้างคอนเทนต์แนวตั้ง 9:16 ความยาว 2 นาที (12 ซีน) "
        "เนื้อหาต้องปลอดภัยระดับ น 13+ ไม่มีคำหยาบ ไม่มีความรุนแรงทางกาย "
        "ไม่พาดพิงบุคคลจริง แบรนด์จริง หรือหน่วยงานจริง ผ่านเกณฑ์สร้างรายได้ "
        "Facebook, TikTok และ YouTube 100%"
    )

    prompt = f"""
    สร้างบทการ์ตูน Stickman 2D ตอนใหม่ล่าสุด 1 ตอน ในธีม: "{theme}"
    ความยาวรวมประมาณ 2 นาที แบ่งเป็น 12 ซีน (ซีนละ ~10 วินาที)

    ข้อห้าม (ห้ามซ้ำกับของเดิมเด็ดขาด):
    - ชื่อเรื่องที่เคยใช้ไปแล้ว: {past_titles}
    - ชื่อตัวละครที่เคยใช้ไปแล้ว: {past_chars}

    ให้ตอบกลับเป็น JSON Object ที่มีโครงสร้างดังนี้เท่านั้น:
    {{
      "title": "ชื่อตอนภาษาไทยที่น่าดึงดูด",
      "moral": "ข้อคิดสั้นๆ คมๆ ปิดท้ายตอนที่คนอยากแชร์ต่อ",
      "characters": [
        {{
          "name": "ชื่อตัวละคร (เช่น ต้น, ภัทร, หัวหน้าชัย)",
          "role": "บทบาท (พระเอก / ตัวร้าย / ผู้ใหญ่ใจดี ฯลฯ)",
          "personality": "บุคลิกนิสัย",
          "outfit_and_look": "รายละเอียดเครื่องแต่งกาย สีเสื้อผ้า ทรงผม/สีผม หรือลักษณะเด่น (ภาษาไทย)",
          "character_sheet_prompt": "English prompt for Character Reference Sheet (clean flat 2D cartoon stickman illustration, smooth round white head, simple expressive black line face, specify exact outfit/colors/hair/accessories, 4 poses in a row, solid light grey background, thin dark outlines, muted flat colors, no shading --ar 16:9)"
        }}
      ],
      "scenes": [
        {{
          "scene_number": 1,
          "duration_sec": 10,
          "camera_angle": "มุมกล้อง (เช่น Medium Shot, Close-up, Wide Shot)",
          "action": "คำอธิบายท่าทางและแอ็กชันในฉาก (ภาษาไทย)",
          "dialogue": "บทพูด/บทพากย์ภาษาไทย (~10 วินาที กระชับ อินง่าย)",
          "ai_image_prompt": "English prompt for 9:16 still image AI. Must include style prefix 'clean flat 2D cartoon stickman illustration, thin dark outlines, smooth round white head, simple expressive black line face, muted flat colors', exact character clothing/hair colors matching characters list, camera angle, action, safe setting, ending with '--ar 9:16'",
          "meta_ai_video_prompt": "English Image-to-Video prompt for Meta AI. Must start with 'Keep the exact same 2D stickman character design, smooth round white head, and [exact outfit/colors] from the reference image. Animate smooth 2D cartoon motion:' followed by 1-2 simple gestures, then 'The character's simple black line mouth opens and closes naturally as if speaking with a [emotion] expression.' End with subtle camera motion (e.g., 'Subtle slow zoom in, steady background, clean flat 2D animation style, no morphing, consistent character lines, vertical 9:16.')"
        }}
      ]
    }}
    """

    print("กำลังออกแบบตัวละคร เขียนบท และสร้าง Prompt ภาพนิ่ง + วิดีโอ Meta AI ครบ 12 ซีน...")
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            temperature=0.85,
        ),
    )

    data = json.loads(response.text)

    # บันทึกประวัติกันซ้ำ
    history.append({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "title": data["title"],
        "character_names": [c["name"] for c in data["characters"]],
    })
    save_history(history)

    # บันทึกไฟล์พร้อมใช้งาน (Markdown + JSON)
    date_str = datetime.now().strftime("%Y%m%d_%H%M")
    md_path = os.path.join(OUTPUT_DIR, f"stickman_{date_str}.md")
    json_path = os.path.join(OUTPUT_DIR, f"stickman_{date_str}.json")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# ตอน: {data['title']}\n\n")
        f.write(f"**ข้อคิดปิดท้าย:** {data['moral']}\n\n")
        f.write("## 1. ข้อมูลตัวละคร & Character Sheet Prompts\n\n")
        for c in data["characters"]:
            f.write(f"### {c['name']} ({c['role']})\n")
            f.write(f"- **บุคลิก:** {c['personality']}\n")
            f.write(f"- **ลักษณะ/เสื้อผ้า:** {c['outfit_and_look']}\n")
            f.write(f"- **Character Sheet Prompt:** `{c['character_sheet_prompt']}`\n\n")

        f.write("## 2. บทพูด ฉาก และ Prompt ภาพนิ่ง + วิดีโอ Meta AI (12 ซีน / ~2 นาที)\n\n")
        for s in data["scenes"]:
            f.write(f"### ซีนที่ {s['scene_number']} ({s['duration_sec']} วินาที)\n")
            f.write(f"- **มุมกล้อง:** {s['camera_angle']}\n")
            f.write(f"- **แอ็กชัน:** {s['action']}\n")
            f.write(f"- **บทพูด/พากย์:** {s['dialogue']}\n")
            f.write(f"- **1. Prompt สร้างภาพนิ่ง (9:16):** `{s['ai_image_prompt']}`\n")
            f.write(f"- **2. Prompt สั่ง Meta AI เคลื่อนไหว (ล็อกหน้า + ขยับปาก):** `{s['meta_ai_video_prompt']}`\n\n")

    print(f"เสร็จเรียบร้อย!\n- ไฟล์สำหรับอ่าน/ก๊อปปี้ Prompt: {md_path}\n- ไฟล์ JSON สำหรับส่งต่อบอท TTS/ตัดต่อ: {json_path}")


if __name__ == "__main__":
    generate_stickman_episode("ดราม่าสังคม/เพื่อนบ้านหรือที่ทำงาน ที่จบแบบกฎแห่งกรรมทันตาและอบอุ่นใจ")
