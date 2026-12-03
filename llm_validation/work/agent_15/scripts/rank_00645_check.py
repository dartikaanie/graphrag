def parse_hex(s): return int(s.lstrip('0x').rstrip('h'), 16)
for t in ['0x08h','0x0ah','080a','0x00h','0x0h']:
    try: print(t, parse_hex(t))
    except ValueError as e: print(t, 'ValueError', e)
