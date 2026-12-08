"""Original deterministic synthetic fixtures. No academic records are read or copied."""
from decimal import Decimal as D


def dataset():
    accounts, sales, forecasts = [], [], []
    categories = ['Break room', 'Chairs', 'Desks', 'Electronics']
    for ri, region in enumerate(['APAC', 'EMEA', 'LATAM', 'NAM']):
        for ai in range(3):
            name = f'Demo {region} {ai + 1}'
            accounts.append(dict(account=name, account_executive='Demo executive',
                                 account_level='Demo', contact_email=f'{ri}-{ai}@example.invalid',
                                 country=f'Demo country {ri + 1}', industry='Demo industry', region=region))
            for year in [2020, 2021]:
                if (region == 'LATAM' and year == 2020) or (ai == 2 and year == 2020) or (ai == 1 and year == 2021):
                    continue
                for qi in range(1, 5):
                    if region == 'APAC' and qi == 2:
                        continue
                    category = categories[(qi + ai) % 4]
                    product = D(10000 + ri * 2000 + ai * 1100 + qi * 350 + (year - 2020) * 700)
                    support = D('250.00')
                    maintenance, parts = D('500.00'), D('100.00')
                    amount = product + support + maintenance + parts
                    if region == 'NAM' and year == 2020 and qi == 1:
                        support = None
                    if region == 'EMEA' and ai == 0 and qi == 1 and year == 2021:
                        product, support, maintenance, parts, amount = D('-1.50'), D(0), D(0), D(0), D('-1.50')
                    sales.append(dict(account=name,category=category,quarter=f'{year} Q{qi}',
                                      quarter_of_year=f'Q{qi}',year=D(year),product=product,maintenance=maintenance,
                                      parts=parts,support=support,total=amount,profit=(amount*D('.3')).quantize(D('.01')),
                                      units_sold=D('1.2345') if qi == 1 else D('12.50')))
            for ci, category in enumerate(categories):
                forecasts.append(dict(account=name,category=category,year=D(2022),
                                      prediction_category='Commit' if ci % 2 else 'Pipeline',
                                      forecast=D(4000+ri*700+ai*500+ci*200),opportunity_age=D(10+ci*30+ai)))
    # A distinct entry with a repeated candidate key; no claim of opportunity identity.
    forecasts.append(dict(forecasts[0], prediction_category='Upside', opportunity_age=D(180)))
    return accounts, sales, forecasts
