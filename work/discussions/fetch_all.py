"""Fetches every discussion topic of a Kaggle competition (topic list via many search queries, plus known ids),
then each topic's full body and all comments. Writes topics.json and a readable all_discussions.md.
Usage: python fetch_all.py SLUG OUTDIR [known_ids.json]"""
import json, sys, time, re, html, os
from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.discussions.types.discussions_api_service import ApiListTopicsRequest, ApiGetTopicRequest, ApiListCommentsRequest
from kagglesdk.discussions.types.discussions_enums import TopicListSortBy, TopicListCategory
SLUG, OUT = sys.argv[1].lower(), sys.argv[2]
known = [t['id'] for t in json.load(open(sys.argv[3]))] if len(sys.argv) > 3 else []
QS = ['enveda', 'CASMI', 'molecule', 'mass spectra', 'spectra', 'spectrum', 'MS/MS', 'SMILES', 'InChIKey', 'formula', 'fingerprint',
      'candidate', 'retrieval', 'ranking', 'top-1', 'top 1', 'accuracy', 'score', 'metric', 'leaderboard', 'LB', 'CV', 'validation',
      'submission', 'notebook', 'baseline', 'model', 'transformer', 'GNN', 'MIST', 'SIRIUS', 'CFM-ID', 'MassSpecGym', 'NIST', 'GNPS',
      'MoNA', 'external data', 'license', 'data', 'dataset', 'test set', 'train', 'leak', 'adduct', 'collision energy', 'precursor',
      'peak', 'library', 'PubChem', 'COCONUT', 'natural product', 'isomer', 'stereo', 'Tanimoto', 'MCES', 'error', 'help', 'question',
      'team', 'merge', 'deadline', 'prize', 'host', 'rules', 'GPU', 'runtime', 'internet', 'thank', 'solution', 'idea', 'paper', 'chemistry',
      'ensemble', 'embedding', 'contrastive', 'DreaMS', 'MS2', 'fragmentation', 'tree', 'scoring', 'CASMI 2026', 'Kaggle', 'issue', 'bug']
api = KaggleApi(); api.authenticate()
def clean(s): return html.unescape(re.sub(r'<br\s*/?>|</p>', '\n', re.sub(r'<(?!br|/p)[^>]+>', '', s or ''))).strip()
def flat(cs, dep=0):
    for c in cs or []:
        yield {'id': c.id, 'author': c.author_name, 'date': str(c.post_date), 'votes': c.votes, 'depth': dep, 'content': clean(c.content)}
        yield from flat(c.replies, dep + 1)
topics = {}
with api.build_kaggle_client() as cl:
    d = cl.discussions.discussion_api_client
    for q in QS:
        for sort in (TopicListSortBy.TOPIC_LIST_SORT_BY_NEW, TopicListSortBy.TOPIC_LIST_SORT_BY_RELEVANCE):
            tok = ''
            for _ in range(10):
                r = ApiListTopicsRequest(); r.search_query = q; r.category = TopicListCategory.TOPIC_LIST_CATEGORY_COMPETITIONS
                r.sort_by = sort; r.page_size = 50
                if tok: r.page_token = tok
                try: resp = d.list_topics(r)
                except Exception as e: print('ERR', q, str(e)[:80]); time.sleep(3); break
                got = [t for t in (resp.topics or []) if SLUG in (t.url or '').lower()]
                for t in got: topics[t.id] = t
                tok = resp.next_page_token
                if not tok or not got: break
                time.sleep(0.4)
        print(f'{q!r}: {len(topics)} topics so far', flush=True)
    ids = sorted(set(topics) | set(known), reverse=True)
    rows = []
    for i, tid in enumerate(ids):
        r = ApiGetTopicRequest(); r.id = tid
        try: t = d.get_topic(r).topic
        except Exception as e: print('ERR get', tid, str(e)[:80]); time.sleep(2); continue
        row = {'id': t.id, 'title': t.title, 'author': t.author_name, 'url': t.url, 'votes': t.votes, 'n_comments': t.comment_count,
               'posted': str(t.post_date), 'last_comment': str(t.last_comment_date), 'body': clean(t.content), 'comments': []}
        tok = ''
        for _ in range(20):
            cr = ApiListCommentsRequest(); cr.topic_id = tid; cr.page_size = 100
            if tok: cr.page_token = tok
            try: cresp = d.list_comments(cr)
            except Exception as e: print('ERR comments', tid, str(e)[:80]); time.sleep(2); break
            row['comments'] += list(flat(cresp.comments)); tok = cresp.next_page_token
            if not tok: break
            time.sleep(0.3)
        rows.append(row); time.sleep(0.3)
        if i % 20 == 0: print(f'fetched {i+1}/{len(ids)}', flush=True)
rows.sort(key=lambda r: r['posted'], reverse=True)
json.dump(rows, open(os.path.join(OUT, 'topics.json'), 'w'), indent=1, ensure_ascii=False)
with open(os.path.join(OUT, 'all_discussions.md'), 'w') as f:
    f.write(f'# All discussions: {SLUG} ({len(rows)} topics, {sum(len(r["comments"]) for r in rows)} comments), newest first\n')
    for r in rows:
        f.write(f'\n\n---\n\n## [{r["id"]}] {r["title"]}\n\n{r["author"]} · posted {r["posted"][:16]} · last comment {r["last_comment"][:16]} · votes {r["votes"]} · comments {r["n_comments"]} · https://www.kaggle.com{r["url"]}\n\n{r["body"]}\n')
        for c in r['comments']:
            f.write('\n' + '> ' * (c['depth'] + 1) + f'**{c["author"]}** ({c["date"][:16]}, votes {c["votes"]}): ' + c['content'].replace('\n', '\n' + '> ' * (c['depth'] + 1)) + '\n')
print('DONE', len(rows), 'topics', sum(len(r['comments']) for r in rows), 'comments')
