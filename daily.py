#!/usr/bin/env python3
import os
import json
import argparse
from datetime import datetime

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'daily.json')

DATE_FORMAT = '%Y-%m-%d'
TIME_FORMAT = '%H:%M:%S'
DATETIME_ISO_FORMAT = '%Y-%m-%dT%H:%M:%S'


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_today():
    return datetime.now().strftime(DATE_FORMAT)


def get_now_time():
    return datetime.now().strftime(DATETIME_ISO_FORMAT)


def add_entry(content, tag=None):
    data = load_data()
    today = get_today()
    
    if today not in data:
        data[today] = []
    
    entry = {
        'id': len(data[today]) + 1,
        'content': content,
        'tag': tag or '其他',
        'time': get_now_time()
    }
    
    data[today].append(entry)
    save_data(data)
    
    print(f"✓ 已记录 [{entry['tag']}] {content} ({entry['time']})")


def generate_report(output=None):
    data = load_data()
    today = get_today()
    
    entries = data.get(today, [])
    
    if not entries:
        print(f"今天({today})还没有记录。")
        return
    
    grouped = {}
    for entry in entries:
        tag = entry['tag']
        if tag not in grouped:
            grouped[tag] = []
        grouped[tag].append(entry)
    
    report_lines = []
    report_lines.append(f'# 项目进展日报 - {today}')
    report_lines.append('')
    report_lines.append(f'**生成时间**: {datetime.now().strftime(f"{DATE_FORMAT} {TIME_FORMAT}")}')
    report_lines.append('')
    report_lines.append('## 今日完成')
    report_lines.append('')
    
    for tag in sorted(grouped.keys()):
        report_lines.append(f'### {tag}')
        report_lines.append('')
        for entry in grouped[tag]:
            time_str = datetime.fromisoformat(entry['time']).strftime('%H:%M')
            report_lines.append(f"- [{time_str}] {entry['content']}")
        report_lines.append('')
    
    total = len(entries)
    report_lines.append(f'**总计**: 今日共完成 {total} 项工作。')
    
    report = '\n'.join(report_lines)
    
    if output:
        with open(output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f'日报已保存到{output}')
    else:
        print(report)


def clear_today():
    data = load_data()
    today = get_today()
    
    if today not in data or not data[today]:
        print(f"今天({today})没有记录，无需清空。")
        return
    
    count = len(data[today])
    confirm = input(f"确定要清空今天({today})的 {count} 条记录吗？(yes/no): ").strip().lower()
    
    if confirm in ('yes', 'y'):
        del data[today]
        save_data(data)
        print(f"✓ 已清空今天的 {count} 条记录。")
    else:
        print("已取消操作。")


def main():
    parser = argparse.ArgumentParser(description='项目进展日报生成工具')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    add_parser = subparsers.add_parser('add', help='添加一条进展记录')
    add_parser.add_argument('content', help='进展内容')
    add_parser.add_argument('--tag', help='标签')
    
    done_parser = subparsers.add_parser('done', help='生成今日日报')
    done_parser.add_argument('--output', help='输出文件路径')
    
    subparsers.add_parser('clear', help='清空今日记录')
    
    args = parser.parse_args()
    
    if args.command == 'add':
        add_entry(args.content, args.tag)
    elif args.command == 'done':
        generate_report(args.output)
    elif args.command == 'clear':
        clear_today()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
