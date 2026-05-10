import os
import json
import random
from typing import List, Dict, Optional

def pick_random_questions_file(folder: str) -> Optional[str]:
    if not os.path.exists(folder):
        return None
    files = [f for f in os.listdir(folder) if f.endswith(".json")]
    if not files:
        return None
    chosen = random.choice(files)
    return os.path.join(folder, chosen)

def load_questions(filename: str) -> List[Dict]:
    try:
        with open(filename, "r", encoding="utf-8") as f:
            questions = json.load(f)
        if not isinstance(questions, list) or len(questions) == 0:
            raise ValueError("Файл не содержит список вопросов")
        return questions
    except Exception as e:
        raise ValueError(f"Ошибка загрузки {filename}: {e}")