#!/usr/bin/env python3
"""Illustrative model, not a recommendation. All figures KRW 100 million."""
from pathlib import Path
import json
root = Path(__file__).resolve().parents[1]
a = json.loads((root/'model/assumptions.json').read_text(encoding='utf-8'))
shares = a['shares_issued'] - a['treasury_shares_nov20']
book = a['q3_parent_equity'] + a['q4_parent_earnings_assumed'] - a['treasury_cost_q4'] - a['q4_dividends_assumed']
net_debt = a['q3_net_debt_company_definition'] + a['treasury_cost_q4'] + a['q4_dividends_assumed'] - a['q4_fcff_assumed']
results = {'status': a['status'], 'shares': shares, 'book_2026e': book, 'net_debt_2026e': net_debt, 'scenarios': {}}
for name, s in a['scenarios'].items():
    assert s['wacc'] > s['g'] and s['ke'] > s['g'] and 0 <= s['g']/s['roic'] <= 1
    rows=[]; b=book; pvr=0; pvf=0
    for i, year in enumerate(range(2027,2032)):
        ebit=s['revenue'][i]*s['margin'][i]; nopat=ebit*(1-a['tax'])
        fcff=nopat+s['da'][i]-s['capex'][i]-s['dnwc'][i]
        ni=s['net_income_parent'][i]; ri=ni-s['ke']*b; dividend=ni*a['payout']; end=b+ni-dividend
        pvr+=ri/(1+s['ke'])**(i+1); pvf+=fcff/(1+s['wacc'])**(i+1)
        rows.append(dict(year=year,revenue=s['revenue'][i],ebit=ebit,nopat=nopat,da=s['da'][i],capex=s['capex'][i],delta_nwc=s['dnwc'][i],fcff=fcff,book_start=b,net_income_parent=ni,dividend=dividend,residual_income=ri,book_end=end))
        b=end
    terminal_fcff=rows[-1]['nopat']*(1+s['g'])*(1-s['g']/s['roic'])
    terminal_ev=terminal_fcff/(s['wacc']-s['g'])
    pv_terminal=terminal_ev/(1+s['wacc'])**5
    enterprise=pvf+pv_terminal
    equity=enterprise-net_debt-a['q3_noncontrolling_equity']
    terminal_ri=(s['terminal_roe']-s['ke'])*b
    pv_ri_terminal=terminal_ri/(s['ke']-s['g'])/(1+s['ke'])**5
    rim=book+pvr+pv_ri_terminal
    results['scenarios'][name]=dict(rows=rows,pv_fcff=pvf,pv_terminal=pv_terminal,enterprise=enterprise,net_debt=net_debt,nci_book_proxy=a['q3_noncontrolling_equity'],dcf_equity=equity,dcf_per_share=equity*100000000/shares,rim_equity=rim,rim_per_share=rim*100000000/shares,terminal_ri=pv_ri_terminal)
results['per_illustration']=[{'multiple': x,'eps_assumption': a['per_normalized_eps_assumption'],'price': x*a['per_normalized_eps_assumption']} for x in a['per_multiples_illustrative']]
(root/'model/results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for n,v in results['scenarios'].items():
    print(n, 'DCF', round(v['dcf_per_share']), 'RIM', round(v['rim_per_share']))
print('Shares:',shares,'; WARNING: outcomes are illustrations, not investable targets')
