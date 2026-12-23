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
        "เชี่ยวชาญคอนเทนต์แนวตั้ง 9:16 ความยาว 2 นาที "
        "กฎเหล็กด้านการกำกับภาพ: ห้ามมีตัวละคร 2 คนอยู่ในเฟรมเดียวกันเด็ดขาด! "
        "ให้ใช้เทคนิค Shot/Reverse Shot (สลับมุมกล้องทีละคน) โดย 1 ซีนต้องมีตัวละครปรากฏแค่ 1 คนเท่านั้น "
        "เนื้อหาต้องปลอดภัย ไม่มีคำหยาบ ไม่มีความรุนแรงทางกาย ไม่พาดพิงบุคคลจริงหรือแบรนด์จริง "
        "ผ่านเกณฑ์สร้างรายได้ Facebook, TikTok และ YouTube 100%"
    )

    prompt = f"""
    สร้างบทการ์ตูน Stickman 2D ตอนใหม่ล่าสุด 1 ตอน ในธีม: "{theme}"
    ความยาวรวมประมาณ 2 นาที แบ่งเป็น 15 ซีน (ซีนละ ~8 วินาที)

    กฎเหล็กที่ต้องทำตามอย่างเคร่งครัด:
    1. ทุกซีนต้องมีตัวละครปรากฏในภาพเพียง 1 คนเท่านั้น (Solo Shot) ห้ามมี 2 คนในซีนเดียวกัน
    2. เวลาตัวละครคุยโต้ตอบกัน ให้แยกเป็นคนละซีน (เช่น ซีน 1 ตัวละคร A พูด -> ซีน 2 ตัดภาพไปที่ตัวละคร B ตอบกลับ)
    3. ห้ามซ้ำกับของเดิม:
       - ชื่อเรื่องที่เคยใช้: {past_titles}
       - ชื่อตัวละครที่เคยใช้: {past_chars}

    ตอบกลับเป็น JSON Object ตามโครงสร้างนี้เท่านั้น:
    {{
      "title": "ชื่อตอนภาษาไทยที่น่าดึงดูด",
      "moral": "ข้อคิดสั้นๆ ปิดท้ายตอน",
      "characters": [
        {{
          "name": "ชื่อตัวละคร",
          "role": "บทบาท",
          "outfit_and_look": "ลักษณะและสีเสื้อผ้า (ภาษาไทย)",
          "character_sheet_prompt": "Pure English prompt for Character Sheet: clean flat 2D cartoon stickman illustration, smooth round white head, simple expressive black line face, exact outfit and colors, 4 poses in a row, solid light grey background, thin dark outlines, muted flat colors --ar 16:9"
        }}
      ],
      "scenes": [
        {{
          "scene_number": 1,
          "character_in_scene": "ชื่อตัวละครที่อยู่ในซีนนี้ (ระบุแค่ 1 คนเท่านั้น)",
          "camera_angle": "มุมกล้อง (เช่น Medium Close-up, Close-up, Medium Shot)",
          "dialogue": "บทพูด/บทพากย์ภาษาไทยล้วนของตัวละครนี้ (~8 วินาที)",
          "ai_image_prompt": "Pure English prompt ONLY for a 9:16 still image. MUST feature ONLY ONE character alone in the frame (solo shot, no other people in background). Include style 'clean flat 2D cartoon stickman illustration, thin dark outlines, smooth round white head, simple expressive black line face, muted flat colors', exact character appearance, camera angle, action, and setting. End with 'solo character, no other people --ar 9:16'. No Thai text.",
          "meta_ai_video_prompt": "Pure English prompt ONLY for Meta AI Image-to-Video. Start with 'Animate this exact image in smooth 2D cartoon style. Keep the single character face, hair, and outfit completely unchanged.' Describe 1-2 simple gestures and natural mouth movement for speaking. End with 'Subtle slow zoom in, steady background, no morphing, no new characters, vertical 9:16.' No brackets, no e.g., no Thai text."
        }}
      ]
    }}
    """

    print("กำลังสร้างบทแบบสลับมุมกล้อง (1 ซีน = 1 ตัวละคร) ครบ 15 ซีน...")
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

    # สร้างโฟลเดอร์ย่อยประจำตอน
    date_str = datetime.now().strftime("%Y%m%d_%H%M")
    ep_dir = os.path.join(OUTPUT_DIR, f"ep_{date_str}")
    os.makedirs(ep_dir, exist_ok=True)

    # 1. เซฟไฟล์ JSON ต้นฉบับ
    with open(os.path.join(ep_dir, "episode_data.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # 2. ไฟล์ตัวละคร (00_characters.txt)
    with open(os.path.join(ep_dir, "00_characters.txt"), "w", encoding="utf-8") as f:
        f.write(f"ตอน: {data['title']}\nข้อคิด: {data['moral']}\n" + "=" * 40 + "\n\n")
        for c in data["characters"]:
            f.write(f"[{c['name']} - {c['role']}]\n")
            f.write(f"ลักษณะ: {c['outfit_and_look']}\n")
            f.write(f"Prompt:\n{c['character_sheet_prompt']}\n\n")

    # 3. ไฟล์บทพูดแยกซีน (01_dialogue.txt)
    with open(os.path.join(ep_dir, "01_dialogue.txt"), "w", encoding="utf-8") as f:
        for s in data["scenes"]:
            f.write(f"[ซีนที่ {s['scene_number']} | คนพูด: {s['character_in_scene']}]\n")
            f.write(f"{s['dialogue']}\n\n")

    # 4. ไฟล์ Prompt ภาพนิ่งล้วนแยกซีน (02_image_prompts.txt)
    with open(os.path.join(ep_dir, "02_image_prompts.txt"), "w", encoding="utf-8") as f:
        for s in data["scenes"]:
            f.write(f"=== SCENE {s['scene_number']} | แนบรูป: {s['character_in_scene']} ({s['camera_angle']}) ===\n")
            f.write(f"{s['ai_image_prompt']}\n\n")

    # 5. ไฟล์ Prompt วิดีโอ Meta AI ล้วนแยกซีน (03_video_prompts.txt)
    with open(os.path.join(ep_dir, "03_video_prompts.txt"), "w", encoding="utf-8") as f:
        for s in data["scenes"]:
            f.write(f"=== SCENE {s['scene_number']} | ตัวละคร: {s['character_in_scene']} ===\n")
            f.write(f"{s['meta_ai_video_prompt']}\n\n")

    print(f"สร้างไฟล์เสร็จสมบูรณ์ (โหมด 1 ซีน = 1 ตัวละคร) ที่โฟลเดอร์: {ep_dir}")


if __name__ == "__main__":
    generate_stickman_episode("ดราม่าสังคม/เพื่อนบ้านหรือที่ทำงาน ที่จบแบบกฎแห่งกรรมทันตาและอบอุ่นใจ")
