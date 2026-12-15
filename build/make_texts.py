#!/usr/bin/env python3
"""Выгрузка текстов всех страниц сайта в папку «тексты на сайте»."""
import os, re, shutil, sys
from bs4 import BeautifulSoup, NavigableString, Tag

SITE = '/home/claude/site'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/outputs/тексты на сайте'
VERSION_NOTE = sys.argv[2] if len(sys.argv) > 2 else ''
BASE = 'https://ipmorozova.ru'

PAGES = [
    ('00 Главная', '', 'index.html'),
    ('01 Основные сведения', 'sveden', 'sveden/index.html'),
    ('02 Структура и органы управления', 'struct', 'struct/index.html'),
    ('03 Документы', 'document', 'document/index.html'),
    ('04 Образование', 'education', 'education/index.html'),
    ('05 Руководство. Педагогический состав', 'employees', 'employees/index.html'),
    ('06 Материально-техническое обеспечение', 'objects', 'objects/index.html'),
    ('07 Платные образовательные услуги', 'paid_edu', 'paid_edu/index.html'),
    ('08 Финансово-хозяйственная деятельность', 'budget', 'budget/index.html'),
    ('09 Вакантные места', 'vacant', 'vacant/index.html'),
    ('10 Доступная среда', 'accessible-environment', 'accessible-environment/index.html'),
    ('11 Стипендии и меры поддержки', 'scholarship', 'scholarship/index.html'),
    ('12 Образовательные стандарты', 'educational-standards', 'educational-standards/index.html'),
    ('13 Международное сотрудничество', 'international-cooperation', 'international-cooperation/index.html'),
    ('14 Контакты', 'contacts', 'contacts/index.html'),
    ('15 Реквизиты', 'requisites', 'requisites/index.html'),
    ('16 Работа с персональными данными', 'personal-data', 'personal-data/index.html'),
    ('17 Публичная оферта', 'oferta', 'oferta/index.html'),
]

HEADER = """ШАПКА САЙТА (на всех страницах)
Учебный центр ИП МОРОЗОВА А.М.
143430, Московская обл., г. Красногорск, рп. Нахабино, ул. Школьная, д. 11, кв. 141
+7 (962) 999-93-62
urmalina@mail.ru
Кнопка: Версия для слабовидящих
Меню: ГЛАВНАЯ | СВЕДЕНИЯ ОБ ОБРАЗОВАТЕЛЬНОЙ ОРГАНИЗАЦИИ (13 подразделов) | КОНТАКТЫ

ПОДВАЛ САЙТА (на всех страницах)
Наши контакты: адрес, телефон, e-mail; «Нашли ошибку? Сообщите нам!»
Разделы: Главная, Сведения об образовательной организации, Контакты
Обратная связь: «Если у вас есть вопросы, задайте их через специальную форму», кнопка «Написать нам»
© 2026 Учебный центр ИП Морозова А.М. · Публичная оферта · Работа с персональными данными
"""

BLOCK = {'p', 'div', 'section', 'article', 'ul', 'ol', 'li', 'table', 'tr', 'h1', 'h2', 'h3', 'h4',
         'header', 'footer', 'figure', 'figcaption', 'blockquote', 'dl', 'dt', 'dd', 'br', 'hr'}


def norm(s):
    return re.sub(r'[ \t ]+', ' ', s).strip()


def inline_text(el):
    """Текст элемента; ссылки на документы дополняются адресом файла."""
    parts = []
    for ch in el.children:
        if isinstance(ch, NavigableString):
            parts.append(str(ch))
        elif isinstance(ch, Tag):
            if ch.name == 'a':
                href = ch.get('href', '')
                t = inline_text(ch)
                if href.startswith('/docs/') or href.startswith('mailto:') is False and href.startswith('http') and 'ipmorozova' not in href:
                    parts.append(f'{t} — {href}')
                else:
                    parts.append(t)
            elif ch.name == 'br':
                parts.append('\n')
            elif ch.name in ('script', 'style', 'svg', 'button'):
                continue
            else:
                parts.append(inline_text(ch))
    return ''.join(parts)


def walk(el, out):
    for ch in el.children:
        if isinstance(ch, NavigableString):
            t = norm(str(ch))
            if t:
                out.append(t)
            continue
        if not isinstance(ch, Tag):
            continue
        n = ch.name
        if n in ('script', 'style', 'svg', 'nav', 'aside', 'button', 'form'):
            continue
        if n in ('h1', 'h2', 'h3', 'h4'):
            out.append('')
            out.append(norm(inline_text(ch)).upper())
            out.append('')
        elif n == 'li':
            dt = ch.find(class_='doc-title')
            if dt:
                a = ch.find('a', href=True)
                line = '• ' + norm(inline_text(dt))
                if a:
                    line += ' — ' + a['href']
                else:
                    sp = ch.find(class_='doc-meta')
                    if sp:
                        line += ' — ' + norm(sp.get_text(' '))
                out.append(line)
                meta = ch.find(class_='doc-meta')
                if meta:
                    for d in meta.find_all('div', recursive=False):
                        t = norm(inline_text(d))
                        if t:
                            out.append('  ' + t)
                note = ch.find(class_='doc-note')
                if note:
                    t = norm(inline_text(note))
                    if t:
                        out.append('  ' + t)
            elif ch.find(list(BLOCK - {'br'})):
                sub = []
                walk(ch, sub)
                sub = [x for x in sub if x != '']
                if sub:
                    out.append('• ' + sub[0])
                    out.extend('  ' + x for x in sub[1:])
            else:
                out.append('• ' + norm(inline_text(ch)))
        elif n == 'tr':
            cells = [norm(inline_text(c)) for c in ch.find_all(['th', 'td'], recursive=False)]
            out.append(' | '.join(cells))
        elif n in ('p', 'dt', 'dd', 'figcaption', 'blockquote'):
            t = norm(inline_text(ch))
            if t:
                out.append(t)
        elif n == 'table':
            out.append('')
            walk(ch, out)
            out.append('')
        elif n in ('ul', 'ol', 'div', 'section', 'article', 'dl', 'thead', 'tbody', 'details', 'summary', 'header', 'footer', 'figure', 'main'):
            # контейнер: если внутри нет блочных потомков — печатаем как строку
            if not ch.find(list(BLOCK - {'br'})):
                t = norm(inline_text(ch))
                if t:
                    out.append(t)
            else:
                walk(ch, out)
        elif n == 'hr':
            out.append('')
        else:
            t = norm(inline_text(ch))
            if t:
                out.append(t)


def page_text(path):
    html = open(os.path.join(SITE, path), encoding='utf-8').read()
    soup = BeautifulSoup(html, 'html.parser')
    main = soup.find('main') or soup.body
    out = []
    walk(main, out)
    # схлопываем пустые строки
    res, blank = [], False
    for line in out:
        if line == '':
            if not blank and res:
                res.append('')
            blank = True
        else:
            res.append(line)
            blank = False
    return '\n'.join(res).strip() + '\n'


if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
combined = ['ТЕКСТЫ САЙТА ipmorozova.ru — Учебный центр ИП Морозова А.М.',
            f'Сформировано 15.12.2026{(" (" + VERSION_NOTE + ")") if VERSION_NOTE else ""}', '', HEADER]
open(os.path.join(OUT, '00 Шапка и подвал.txt'), 'w', encoding='utf-8-sig').write(HEADER)
for name, slug, path in PAGES:
    title = name[3:]
    url = f'{BASE}/{slug}/' if slug else f'{BASE}/'
    body = page_text(path)
    txt = f'{title}\nАдрес страницы: {url}\n{"=" * 60}\n{body}'
    open(os.path.join(OUT, name + '.txt'), 'w', encoding='utf-8-sig').write(txt)
    combined += ['', '#' * 60, txt]
open(os.path.join(OUT, 'ВСЕ ТЕКСТЫ САЙТА (один файл).txt'), 'w', encoding='utf-8-sig').write('\n'.join(combined))
print('pages:', len(PAGES))
