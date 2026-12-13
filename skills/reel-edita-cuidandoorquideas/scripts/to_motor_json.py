#!/usr/bin/env python3
"""Convierte la salida de transcribe_groq.py ([{text,start,end}]) al formato que esperan
islands.py / verify-cut.py / captions.py ({"words":[{word,start,end}]}).
Uso: to_motor_json.py entrada.json salida.json"""
import json, sys
src, dst = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
ws = d.get("words", d) if isinstance(d, dict) else d
out = {"words": [{"word": w.get("word", w.get("text", "")), "start": w["start"], "end": w["end"]} for w in ws]}
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(out['words'])} palabras -> {dst}")
