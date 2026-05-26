#!/usr/bin/env python3
"""将B站AI字幕SRT文件转换为整洁的Markdown文字稿"""
import re
import sys
import os

def srt_to_md(srt_file, md_file, title, video_url, duration):
    with open(srt_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 解析SRT：提取时间戳和文字
    blocks = content.strip().split('\n\n')
    entries = []
    for block in blocks:
        parts = block.strip().split('\n')
        if len(parts) < 2:
            continue
        # 找时间戳行
        time_line = ''
        text_lines = []
        for p in parts:
            if '-->' in p:
                time_line = p
            elif p and not re.match(r'^\d+$', p):
                text_lines.append(p)
        text = ' '.join(text_lines).strip()
        if text and time_line:
            # 提取开始时间（秒）
            m = re.match(r'(\d+):(\d+):(\d+)[,.](\d+)', time_line)
            if m:
                h, mi, s = int(m.group(1)), int(m.group(2)), int(m.group(3))
                start_sec = h * 3600 + mi * 60 + s
                entries.append((start_sec, text))

    # 去重连续相同句子
    merged = []
    prev = ''
    for sec, text in entries:
        if text != prev:
            merged.append((sec, text))
            prev = text

    # 按时间分段：每隔约3分钟（180秒）或遇到明显停顿（>5秒间隔）换段
    # 同时每积累约15句也换段
    paragraphs = []
    chunk_texts = []
    chunk_start_sec = 0
    prev_sec = 0

    for i, (sec, text) in enumerate(merged):
        gap = sec - prev_sec if prev_sec > 0 else 0
        chunk_texts.append(text)

        # 换段条件：积累了15句，或时间间隔>8秒，或距段落开始超过180秒
        should_break = (
            len(chunk_texts) >= 15 or
            (gap > 8 and len(chunk_texts) >= 5) or
            (sec - chunk_start_sec >= 180 and len(chunk_texts) >= 8)
        )

        if should_break and i < len(merged) - 1:
            paragraphs.append(''.join(chunk_texts))
            chunk_texts = []
            chunk_start_sec = sec

        prev_sec = sec

    if chunk_texts:
        paragraphs.append(''.join(chunk_texts))

    # 生成Markdown
    md_content = f"""# {title}

> 视频链接: {video_url}  
> 来源: B站 AI 字幕  
> 时长: {duration}

---

"""
    md_content += '\n\n'.join(paragraphs)

    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(md_content)

    char_count = sum(len(p) for p in paragraphs)
    print(f'完成！共 {len(merged)} 段字幕，合并为 {len(paragraphs)} 段落')
    print(f'文件大小: {len(md_content)} 字符，正文约 {char_count} 字')
    return len(merged), len(paragraphs)

if __name__ == '__main__':
    if len(sys.argv) < 5:
        print("用法: python3 srt_to_md.py <srt文件> <md文件> <标题> <视频URL> [时长]")
        sys.exit(1)
    srt_file = sys.argv[1]
    md_file = sys.argv[2]
    title = sys.argv[3]
    video_url = sys.argv[4]
    duration = sys.argv[5] if len(sys.argv) > 5 else "未知"
    srt_to_md(srt_file, md_file, title, video_url, duration)
