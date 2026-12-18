import json, os, urllib.request
from pathlib import Path

query = """{user(login:"RoyalCoder88"){
 repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
 followers{totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionCount date}}}}
}}"""
req = urllib.request.Request("https://api.github.com/graphql",
    json.dumps({"query":query}).encode(),
    {"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=30) as response:
    result=json.load(response)
if result.get("errors"):
    raise RuntimeError(result["errors"])
user=result["data"]["user"]
cal=user["contributionsCollection"]["contributionCalendar"]
days={(i,d["weekday"]):d for i,w in enumerate(cal["weeks"]) for d in w["contributionDays"]}
assert len(days)>350
def save(name,height,body):
    Path("assets/"+name+".svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {height}" font-family="Arial,sans-serif">{body}</svg>')
stats=""
for i,(label,n) in enumerate([("Contributions",cal["totalContributions"]),("Active days",sum(d["contributionCount"]>0 for d in days.values())),("Public repos",user["repositories"]["totalCount"]),("Followers",user["followers"]["totalCount"])]):
    stats+=f'<g transform="translate({i*252} 0)"><rect width="243" height="130" rx="14" fill="#171328"/><text x="22" y="65" font-size="46" font-weight="bold" fill="#bb94ff">{n:,}</text><text x="22" y="103" font-size="22" fill="#eee9ff">{label}</text></g>'
dates=sorted(d["date"] for d in days.values())
save("stats",174,stats+f'<text x="5" y="162" font-size="18" fill="#9985c0">GitHub calendar   /   {dates[0]} — {dates[-1]}     ·     Repositories and followers as of {dates[-1]}</text>')
width=len(cal["weeks"])
route=[(x,y) for y in range(7) for x in (range(width) if y%2==0 else reversed(range(width)))]
step=980/width
coords=[f"{10+(x+.5)*step:.1f} {19+y*19}" for x,y in route]
grid='<rect width="1000" height="152" rx="14" fill="#10101c"/>'
for i,key in enumerate(route):
    if key not in days: continue
    n=days[key]["contributionCount"]
    color=["232137","52348e","8050cd","ac77fa","dcc4ff"][min(4,n.bit_length())]
    delay=round(100*(i+7)/(len(route)+16),3)
    style=f'<style>@keyframes eat{i}{{0%,{delay}%{{fill:#{color}}}{delay+.2}%,98%{{fill:#232137}}}}@media(prefers-reduced-motion:no-preference){{#c{i}{{animation:eat{i} 28s linear infinite}}}}</style>' if n else ""
    grid+=style+f'<rect id="c{i}" transform="translate({coords[i]})" x="-7" y="-7" width="14" height="14" rx="3" fill="#{color}"/>'
path="M"+" L".join(coords)
grid+='<style>@media(prefers-reduced-motion:reduce){.snake{display:none}}</style><g class="snake">'
for j in reversed(range(7)):
    grid+=f'<circle r="{8-j*.65}" fill="{["#fff","#decaff","#ccacff","#b88aff","#a272fb","#8256ce","#673aab"][j]}"><animateMotion dur="28s" repeatCount="indefinite" calcMode="linear" keyTimes="0;{(7+j)/(len(route)+16)};{(len(route)+6+j)/(len(route)+16)};1" keyPoints="0;0;1;1" path="{path}"/></circle>'
save("snake",152,grid+"</g>")
