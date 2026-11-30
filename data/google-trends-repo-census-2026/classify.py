import os, re, sys, json, csv
root = sys.argv[1]
pats = {
 'pytrends': r'\bpytrends\b|TrendReq\(',
 'trendspy': r'\btrendspy\b',
 'serpapi': r'serpapi|engine["\']?\s*[:=]\s*["\']google_trends',
 'gtrendsR': r'gtrendsR',
 'npm_google_trends_api': r'google-trends-api',
 'bigquery_public': r'bigquery-public-data\.google_trends',
 'rss_trending': r'trends\.google\.[a-z.]+/trending/rss|trendingsearches/daily/rss|/trends/hottrends',
 'direct_api': r'trends\.google\.[a-z.]+/trends/api/(explore|widgetdata)',
 'official_api': r'trends\.googleapis\.com',
 'browser': r'(playwright|selenium|puppeteer)',
 'apify': r'apify',
 'dataforseo': r'dataforseo',
 'other_paid': r'scrapingdog|searchapi\.io|brightdata|oxylabs|zenrows|scraperapi',
 'csv_file': r'multiTimeline|geoMap|\.read_csv\(',
}
exts = ('.py','.ipynb','.js','.ts','.mjs','.tsx','.jsx','.r','.R','.go','.rmd','.Rmd','requirements.txt','package.json','pyproject.toml','.sh')
rows=[]
for d in sorted(os.listdir(root)):
    p=os.path.join(root,d); hits={k:0 for k in pats}; trendsref=0; code_files=0
    for dp,dn,fn in os.walk(p):
        if '.git' in dp or 'node_modules' in dp or 'venv' in dp or 'site-packages' in dp: continue
        for f in fn:
            if not f.endswith(exts): continue
            if f.endswith(('.py','.ipynb','.js','.ts','.r','.R','.go','.mjs','.tsx','.jsx')): code_files+=1
            try: t=open(os.path.join(dp,f),errors='ignore').read(2_000_000)
            except: continue
            for k,r in pats.items():
                if re.search(r,t,re.I if k not in('gtrendsR',) else 0): hits[k]+=1
            if 'trends.google' in t: trendsref+=1
    rows.append(dict(repo=d.replace('_','/',1),code_files=code_files,trends_url_files=trendsref,**hits))
w=csv.DictWriter(sys.stdout,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
