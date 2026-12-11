"""Re-scan the competition forum: topic list (RECENT + HOT + TOP), fetch topics that are new or have new comments since a previous scan.
usage: python3 work/tools/forum_scan.py <prev_topics.json> <outdir>"""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import AUTH_HEADER
H = {'Authorization': AUTH_HEADER, 'Content-Type': 'application/json'}
prev = {t['id']: t for t in json.load(open(sys.argv[1]))}; out = sys.argv[2]; os.makedirs(out, exist_ok=True)
def post(ep, body):
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/i/' + ep, data=json.dumps(body).encode(), headers=H, method='POST'), timeout=120))
        except Exception as e:
            print('retry', ep, repr(e)[:120], flush=True); time.sleep(20 * (i + 1))
    return {}
topics = {}
for sort, pages in (('RECENT', 15), ('HOT', 3), ('TOP', 3)):
    for page in range(1, pages + 1):
        r = post('discussions.DiscussionsService/GetTopicListByForumId', {'forumId': 11293906, 'sortBy': sort, 'page': page})
        ts = r.get('topics') or []
        for t in ts: topics.setdefault(t['id'], t)
        if not ts: break
        time.sleep(0.5)
json.dump(list(topics.values()), open(os.path.join(out, '_topics.json'), 'w'))
new = [t for t in topics.values() if t['id'] not in prev]
upd = [t for t in topics.values() if t['id'] in prev and t.get('commentCount', 0) > prev[t['id']].get('commentCount', 0)]
print('topics', len(topics), '| new', len(new), '| with new comments', len(upd))
for t in sorted(new + upd, key=lambda t: -t['id']):
    d = post('discussions.DiscussionsService/GetForumTopicById', {'forumTopicId': t['id'], 'includeComments': True})
    json.dump(d, open(os.path.join(out, f"{t['id']}.json"), 'w'))
    ft = d.get('forumTopic', {}); fm = ft.get('firstMessage') or {}
    tag = 'NEW' if t['id'] not in prev else f"+{t.get('commentCount', 0) - prev[t['id']].get('commentCount', 0)} comments"
    print(f"[{tag}] {t['id']} | {t.get('title', '')[:90]} | by {ft.get('authorUserName')} | rank {fm.get('competitionRanking')} | comments {t.get('commentCount')}", flush=True)
    time.sleep(1)
