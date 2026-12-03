import re
s='<!DOCTYPE HTML PUBLIC "-<!DO/W3C//DTD C 1.0Traitional//E'
m=re.search(r'[\S\s]*',s)
print("repr shows", len(re.search(r"match='(.*)>",repr(m)).group(1)), "chars; group(0) len", len(m.group(0)))
print(m[0]==s, m.group()==s, s[m.start():m.end()]==s)
print(re.findall(r'[\S\s]*',s)==[s,''])
h='<html><script>\n<div>\nim here\n</div>\n</script></html>'
print(re.findall(r'<script>(.*?)</script>',h,re.S))
print(re.search(r'<script>[\S\s]*</script>',h).group(0)==h[6:-7])
print(re.fullmatch(r'[\S\s]*',s).group(0)==s)
