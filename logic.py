# logic.py
import math

import easyocr
import os
from sympy import symbols, Eq, solve, simplify, sympify
from sympy.parsing.sympy_parser import parse_expr
from sympy.core.sympify import SympifyError

reader = easyocr.Reader(['en'], gpu=False)


import re
x = symbols('x')

def solve_equation(eq_str: str):
    eq_str = re.sub(r'√\s*\(?\s*([\d\.]+)\s*\)?', r'sqrt(\1)', eq_str)

    if '=' not in eq_str:
        raise ValueError("Tenglama 'chap = o‘ng' ko‘rinishida bo‘lishi kerak.")

    left_str, right_str = eq_str.split('=', 1)

    # sympy uchun xavfsiz pars qilish
    locals_map = {'x': x, 'sqrt': math.sqrt}
    left = sympify(left_str, locals=locals_map)
    right = sympify(right_str, locals=locals_map)

    sol = solve(Eq(left, right), x)
    return sol



print("Yechim(lar):")

def clean_equation(text: str) -> str:
    text = text.lower()

    # OCRdan keladigan noto'g'ri belgilarni almashtirish
    replacements = {
        '−': '-',  # minus belgisi
        '–': '-',  # uzun chiziq
        '—': '-',  # uzun chiziq
        '÷': '/',
        '×': '*',
        '.': '*',
        '·': '*',
        '⋅': '*',
        '^': '**',
        '-': '=',
        '＝': '=',  # Ba'zida fullwidth tenglik belgisi (Unicode) keladi
        '﹦': '=',  # boshqa tenglik belgisi varianti
        # hech qanday '-' ni '=' ga almashtirmang!
    }
    for old, new in replacements.items():
        text = text.replace(old, new)

    # Qo'shimcha: '==' ni bitta '=' ga almashtirish (agar bo'lsa)
    text = text.replace('==', '=')

    # Bo'sh joylarni olib tashlash
    text = text.replace(' ', '')

    # Raqam va harf orasiga '*'
    text = re.sub(r'(\d)([a-z])', r'\1*\2', text)
    text = re.sub(r'([a-z])(\d)', r'\1*\2', text)

    # Harf-harf orasiga '*'
    text = re.sub(r'([a-z])([a-z])', r'\1*\2', text)

    # Qavslar bilan * qo'yish
    text = re.sub(r'(\d|\w)\(', r'\1*(', text)
    text = re.sub(r'\)(\d|\w)', r')*\1', text)

    return text




def extract_equation_from_image(image_path: str) -> str:
    results = reader.readtext(image_path, detail=0, paragraph=True)
    full_text = ' '.join(results)
    print("OCR to‘liq natijasi:", results)
    print("full_text:", full_text)

    matches = re.findall(r'[0-9a-zA-Z+\-*/^=() .]+', full_text)
    for m in matches:
        # Tenglama bo‘lsa yoki kamida o‘zgaruvchi + raqam bo‘lsa
        if '=' in m or re.search(r'[a-zA-Z]', m):
            return clean_equation(m)
    return None


def solve_equation(equation_str: str):
    try:
        if '=' in equation_str:
            left, right = equation_str.split('=')
            vars_in_eq = re.findall(r'[a-zA-Z]', equation_str)
            vars_unique = list(set(vars_in_eq))
            symbols_list = symbols(vars_unique)

            left_expr = parse_expr(left)
            right_expr = parse_expr(right)
            equation = Eq(left_expr, right_expr)

            solution = solve(equation, *symbols_list, dict=True)

            return solution
        else:
            # Oddiy ifoda → 2+2*3
            result = simplify(equation_str)
            return result
    except Exception as e:
        return f"Xatolik: {e}"
