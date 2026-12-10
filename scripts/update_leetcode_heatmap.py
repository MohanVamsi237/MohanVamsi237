#!/usr/bin/env python3
"""Refresh a compact LeetCode calendar SVG from the public calendar endpoint."""
import json, urllib.request, datetime, html, pathlib
URL='https://alfa-leetcode-api.onrender.com/B_Mohan_Vamsi/calendar'
OUT=pathlib.Path('assets/leetcode-heatmap.svg')
req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0'})
with urllib.request.urlopen(req,timeout=30) as response: data=json.load(response)
calendar=data.get('submissionCalendar') or data.get('calendar') or {}
items=sorted(((int(ts),int(count)) for ts,count in calendar.items()))[-364:]
if not items: raise SystemExit('No calendar entries returned; leaving existing SVG unchanged.')
max_count=max(1,max(c for _,c in items)); colors=['#172554','#1e3a8a','#1d4ed8','#2563eb','#38bdf8']
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 150"><rect width="1000" height="150" rx="14" fill="#0b1020"/>','<text x="30" y="32" fill="#cbd5e1" font-family="Arial" font-size="17">LeetCode submissions · last 52 weeks</text>','<g transform="translate(30 52)">']
for i,(ts,count) in enumerate(items):
 x=(i//7)*18; y=(i%7)*12; level=min(4,int(count/max_count*4)); date=datetime.datetime.fromtimestamp(ts,datetime.timezone.utc).strftime('%Y-%m-%d')
 parts.append(f'<rect x="{x}" y="{y}" width="13" height="8" rx="2" fill="{colors[level]}"><title>{html.escape(date)}: {count} submissions</title></rect>')
parts.append('</g></svg>'); OUT.write_text(''.join(parts),encoding='utf-8')
