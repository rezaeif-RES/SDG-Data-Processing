"""
Commented guide version of the SDG-on-NUTS2 workflow.

Purpose of this script
----------------------
This script reads EXPANSE scenario outputs together with several external
statistical and assumption tables, then computes a set of official SDG indicators
and target-related SDG proxies at NUTS2 level for each scenario.

How the script is organised
---------------------------
1. Define the main input and output folders.
2. Load shared projection/statistical inputs used by multiple indicators.
3. Build 2035 regional population, labour-force, employment, and GDP helper tables.
4. Define helper functions that are reused later in the script.
5. Loop over scenarios and compute each SDG/proxy block one by one.
6. Save NUTS2-level outputs per scenario and Europe-level summaries across scenarios.

Important implementation notes
------------------------------
- Most scenario results are calculated at NUTS2 level.
- Whenever an asset is attached to a model bus rather than a single NUTS2 region,
  the script allocates that quantity evenly across all NUTS2 regions mapped to the bus.
- Many outputs are target-related study proxies rather than exact reproductions of the
  official UN indicator methodology. The matching logic is documented in the
  accompanying supplementary methodology file.
- All file paths are now controlled from INPUT_DIR and OUTPUT_DIR at the beginning.
"""

# ==================================================================================================
# 1. IMPORTS
# ==================================================================================================
import pandas as pd
import numpy as np
from pathlib import Path


# ==================================================================================================
# 2. USER INPUT / OUTPUT DIRECTORIES
# ==================================================================================================
# Change only these two paths when running the script on another computer.

INPUT_DIR = Path(r"/Users/farzaneh/Desktop/SDG_Data_Processing_Code")
OUTPUT_DIR = Path(r"/Users/farzaneh/Desktop/Output")

# Frequently used subfolders
SCENARIO_DIR = INPUT_DIR / "Results" 
ASSUMPTION_DIR = INPUT_DIR / "Our Assumption"
XPANSE_DIR = INPUT_DIR  / "xpanse data"


# ==================================================================================================
# 3. SCENARIOS
# ==================================================================================================
# List of scenario folders that will be processed one by one.
# 'Current' acts as the baseline/reference in a few later proxy calculations.
scenarios = [
    'Current',
    # 'Frozen',
    # 'EU coal phase out',
    # 'Fitfor55',
    # 'Min cost'
]


# ==================================================================================================
# 4. SHARED INPUT DATA
# ==================================================================================================
# Read country-level forward assumptions/projections.
Fu_data = pd.read_excel(ASSUMPTION_DIR / "RATE.xlsx",index_col='index')

# Country-level 2018 population.
Pop_N0_2018 = pd.read_excel(XPANSE_DIR / "Population Countries_2018.xlsx",sheet_name='Sheet 1',skiprows=10,index_col='GEO (Codes)',usecols="A:C")

# NUTS2-level 2018 population.
Pop_N2_2018 = pd.read_excel(
    XPANSE_DIR / "Population NUTS2_2018.xlsx",
    sheet_name='Sheet 1',
    skiprows=10,
    index_col='GEO (Codes)',
    usecols="A:C",
    nrows=354
)

# NUTS2-level 2018 labour force.
LF_N2_2018 = pd.read_excel(
    XPANSE_DIR / "Labor Force NUTS2_2018.xlsx",
    sheet_name='Sheet 1',
    skiprows=10,
    index_col='GEO (Codes)',
    usecols="A:C",
    nrows=359
)

# Country-level 2018 labour force.
LF_N0_2018 = pd.read_excel(
    XPANSE_DIR / "Labor Force Countries_2018.xlsx",
    sheet_name='Sheet 1',
    skiprows=10,
    index_col='GEO (Codes)',
    usecols="A:C"
)

# Country-level 2018 employed persons.
EP_N0_2018 = pd.read_excel(
    XPANSE_DIR / "Employed Persons Countries 2018.xlsx",
    sheet_name='Sheet 1',
    skiprows=10,
    index_col='GEO (Codes)',
    usecols="A:C"
)

# NUTS2-level 2018 employed persons.
EP_N2_2018 = pd.read_excel(
    XPANSE_DIR / "Employed Persons NUTS2 2018.xlsx",
    sheet_name='Sheet 1',
    skiprows=10,
    index_col='GEO (Codes)',
    usecols="A:C",
    nrows=359
)

# Extract the 2-letter country code from each NUTS2 code.
Pop_N2_2018['C_code'] = [Pop_N2_2018.index[i][:2] for i in range(len(Pop_N2_2018.index))]
Pop_N2_2018['C_Level'] = Pop_N2_2018['C_code'].map(Pop_N0_2018['Unnamed: 2'])
Pop_N2_2018['Unnamed: 2'] = Pop_N2_2018['Unnamed: 2'].replace({':': None})
Pop_N2_2018['Rate'] = Pop_N2_2018['Unnamed: 2'] / Pop_N2_2018['C_Level']
Pop_N2_2018['2035_C'] = Pop_N2_2018['C_code'].map(Fu_data['Population-2035'])
Pop_N2_2018['2035_N-P'] = Pop_N2_2018['2035_C'] * Pop_N2_2018['Rate']

# Labour force projection.
LF_N2_2018['C_code'] = [LF_N2_2018.index[i][:2] for i in range(len(LF_N2_2018.index))]
LF_N2_2018['C_Level'] = LF_N2_2018['C_code'].map(LF_N0_2018['Unnamed: 2'])
LF_N2_2018['Unnamed: 2'] = LF_N2_2018['Unnamed: 2'].replace({':': None})
LF_N2_2018['Rate'] = LF_N2_2018['Unnamed: 2'] / LF_N2_2018['C_Level']
LF_N2_2018['2035_C'] = LF_N2_2018['C_code'].map(Fu_data['Labor force-2035'])
LF_N2_2018['2035_N-L'] = LF_N2_2018['2035_C'] * LF_N2_2018['Rate']

# Employed persons projection.
EP_N2_2018['C_code'] = [EP_N2_2018.index[i][:2] for i in range(len(EP_N2_2018.index))]
EP_N2_2018['C_Level'] = EP_N2_2018['C_code'].map(EP_N0_2018['Unnamed: 2'])
EP_N2_2018['Unnamed: 2'] = EP_N2_2018['Unnamed: 2'].replace({':': None})
EP_N2_2018['Rate'] = EP_N2_2018['Unnamed: 2'] / EP_N2_2018['C_Level']
EP_N2_2018['2035_C'] = EP_N2_2018['C_code'].map(Fu_data['Employment-2035'])
EP_N2_2018['2035_N-E'] = EP_N2_2018['2035_C'] * EP_N2_2018['Rate']

# Regional GDP input.
GDP_2018 = pd.read_excel(XPANSE_DIR / "GDP-NUTS2.xlsx",skiprows=8,sheet_name='Sheet 1',index_col='GEO (Codes)')

# Country-level GDP time series.
GDP_Country = pd.read_excel(XPANSE_DIR / "Euro GDP County.xlsx",sheet_name='Sheet 1',skiprows=9,index_col='GEO (Codes)')

GDP_Country = GDP_Country.join(Fu_data['GDP-2035'] / 1e6)
GDP_Country['Rate'] = GDP_Country['GDP-2035'] / GDP_Country['2018']

# Country-specific electricity-sector contribution to GDP.
ELec_Share = pd.read_excel(ASSUMPTION_DIR / "ElecGDP_2018.xlsx",header=10,usecols='A,F',sheet_name='Sheet 1',nrows=45,index_col='GEO (Codes)'
                           ).fillna(1.38)['Contrinution of Elec Sec in GDP'].to_dict()

GDP_2018['C_code'] = [GDP_2018.index[i][:2] for i in range(len(GDP_2018.index))]
GDP_2018['Rate'] = EP_N2_2018['C_code'].map(GDP_Country['Rate'])
GDP_2018['Unnamed: 2'] = GDP_2018['Unnamed: 2'].replace({':': None})
GDP_2018['Elec share'] = GDP_2018.index.str[:2].map(ELec_Share)
GDP_2018['Elec GDP 18'] = GDP_2018['Elec share'] * GDP_2018['Unnamed: 2'] / 100
GDP_2018['Elec GDP 35'] = GDP_2018['Elec GDP 18'] * GDP_2018['Rate']

Wages_2035 = pd.read_excel(ASSUMPTION_DIR/"NUTS2_wages_2024_2035.xlsx",sheet_name="NUTS2 wages",index_col="NUTS2",usecols="A,E")


# ==================================================================================================
# 5. EUROPE-LEVEL RESULT DICTIONARIES
# ==================================================================================================
SDG_7_2_1 = {}
SDG_13_2_2 = {}
SDG_15_3_1 = {}
SDG_6_4_2 = {}
SDG_8_1_1 = {}
SDG_8_5_2 = {}
SDG_12_2_2 = {}
SDG_14_5_1 = {}
SDG_9_4_1 = {}
SDG_7_b = {}
SDG_10_2 = {}
SDG_10_4 = {}
SDG_17_3 = {}
SDG_9_5 = {}
SDG_7_1 = {}
SDG_3_9 = {}
SDG_12_c = {}
SDG_11_6 = {}
SDG_14_3 = {}
SDG_11_3 = {}


# ==================================================================================================
# 6. HELPER FUNCTIONS
# ==================================================================================================
def read_file(scenario):
    """
    Read all scenario-specific EXPANSE CSV files from the folder of a given scenario.

    Returns:
    generator, generator_p, loads_p_set, links, link_p0,
    lines, lines_p0, storage_units, storage_units_p
    """
    folder = SCENARIO_DIR / scenario

    generator = pd.read_csv(folder / "generators.csv", index_col='name')
    generator_p = pd.read_csv(folder / "generators_p.csv", index_col='name')
    loads_p_set = pd.read_csv(folder / "loads_p_set.csv", index_col=0)
    links = pd.read_csv(folder / "links.csv", index_col='name')
    link_p0 = pd.read_csv(folder / "links_p0.csv", index_col='name')
    lines = pd.read_csv(folder / "lines.csv", index_col='name')
    lines_p0 = pd.read_csv(folder / "lines_p0.csv", index_col='name')
    storage_units = pd.read_csv(folder / "storage_units.csv", index_col='name')
    storage_units_p = pd.read_csv(folder / "storage_units_p.csv", index_col='name')

    return [generator,generator_p,loads_p_set,links,link_p0,lines,lines_p0,storage_units,storage_units_p]


def renewable_investment_data(generator_x, storage_units_x, bus_list, cost, life, Renewable_carrier):
    """
    Compute annualised renewable investment by NUTS2 region and by carrier.
    Used later for the SDG target 17.3 proxy.
    """
    RE_inv = generator_x.query('carrier in @Renewable_carrier')[['NUTS_ID', 'carrier', 'p_nom_opt']].copy()
    RE_inv['Investment (M€/yr)'] = [RE_inv.at[i, 'p_nom_opt'] * cost[RE_inv.at[i, 'carrier']] * 1000 / (1e6 * life[RE_inv.at[i, 'carrier']])
                                    for i in RE_inv.index]

    hydro_inv = storage_units_x.query('carrier=="hydro"')[['bus', 'carrier', 'p_nom_opt']].copy()

    a = []
    b = []
    c = []
    for i in hydro_inv.index:
        if hydro_inv.at[i, 'bus'] in bus_list.index:
            for j in bus_list[hydro_inv.at[i, 'bus']]:
                a.append(j)
                c.append(hydro_inv.at[i, 'carrier'])
                b.append(hydro_inv.at[i, 'p_nom_opt'] * cost[hydro_inv.at[i, 'carrier']] * 1000 / (1e6 * life[hydro_inv.at[i, 'carrier']] 
                                                                                                   * len(bus_list[hydro_inv.at[i, 'bus']]))  )

    Hydro_inv_NUTS = pd.DataFrame(a, columns=['NUTS_ID'])
    Hydro_inv_NUTS.insert(1, 'carrier', c)
    Hydro_inv_NUTS.insert(2, 'Investment (M€/yr)', b)

    RE_inv = RE_inv[['NUTS_ID', 'carrier', 'Investment (M€/yr)']]
    RE_inv = pd.concat([RE_inv, Hydro_inv_NUTS], axis=0)

    RE_inv_NUTS = RE_inv.groupby('NUTS_ID')['Investment (M€/yr)'].sum().to_frame(name='RE Investment (M€/yr)')
    RE_inv_carrier = RE_inv.groupby('carrier')['Investment (M€/yr)'].sum().to_frame(name='RE Investment (M€/yr)')

    return RE_inv_NUTS, RE_inv_carrier


def renewable_generation_nuts(generator_x, generator_p_x, storage_units_p_x, bus_list, Renewable_carrier):
    """
    Compute renewable electricity generation available to each NUTS2 region.
    Includes renewable generator dispatch and hydro storage discharge allocated via buses.
    """
    if 'Total' in generator_p_x.index:
        gen_table = generator_p_x.T[['Total', 'Carrier', 'NUTS2 ID']].copy()
        gen_table['Total Gen (TWh)'] = pd.to_numeric(gen_table['Total'], errors='coerce').fillna(0) / 1e6
    else:
        gen_table = (generator_p_x.sum() / 1e6).to_frame(name='Total Gen (TWh)')
        gen_table['Carrier'] = gen_table.index.map(generator_x['carrier'])
        gen_table['NUTS2 ID'] = gen_table.index.map(generator_x['NUTS_ID'])
        gen_table['Total Gen (TWh)'] = pd.to_numeric(gen_table['Total Gen (TWh)'], errors='coerce').fillna(0)

    gen_table['Renewable Gen (TWh)'] = np.where(
        gen_table['Carrier'].isin(Renewable_carrier),
        gen_table['Total Gen (TWh)'],
        0
    )

    RE_gen_NUTS = (
        gen_table.groupby('NUTS2 ID')['Renewable Gen (TWh)']
        .sum()
        .to_frame(name='Renewable Gen (TWh)')
    )

    hydro = storage_units_p_x.filter(regex='hydro$').copy()
    hydro.loc['Total'] = hydro.sum() / 1e6
    hydro = hydro.iloc[-1:]

    a = []
    b = []
    for i in hydro.columns:
        if i[:-6] in bus_list.index:
            for j in bus_list[i[:-6]]:
                a.append(j)
                b.append(hydro.at['Total', i] / len(bus_list[i[:-6]]))

    Hydro_df = pd.DataFrame(b, columns=['Hydro Gen (TWh)'], index=a)
    Hydro_df = Hydro_df.groupby(Hydro_df.index)['Hydro Gen (TWh)'].sum().to_frame(name='Hydro Gen (TWh)')

    RE_gen_NUTS = RE_gen_NUTS.join(Hydro_df).fillna(0)
    RE_gen_NUTS['Renewable Source (TWh)'] = RE_gen_NUTS['Renewable Gen (TWh)'] + RE_gen_NUTS['Hydro Gen (TWh)']

    return RE_gen_NUTS[['Renewable Source (TWh)']]


# ==================================================================================================
# 7. MAIN SCENARIO LOOP
# ==================================================================================================
for scenario in scenarios:

    generator, generator_p, loads_p_set, links, link_p0, lines, lines_p0, storage_units, storage_units_p = read_file(scenario)

    # Regional land area.
    NUTS_Area = pd.read_csv(ASSUMPTION_DIR / "Area from Geo file.csv", index_col='NUTS2')

    # Technology cost and lifetime assumptions.
    assumptions = pd.read_csv(ASSUMPTION_DIR / "costs.csv", index_col='technology')

    # Additional input table.
    data_2021 = pd.read_csv(ASSUMPTION_DIR / "data-2021.csv", index_col='CODE')

    # Bus-to-NUTS2 mapping table.
    Expanse_N2 = pd.read_excel(
        ASSUMPTION_DIR / "Source Data -Sasse 2023.xlsx",
        sheet_name='NUTS2_Regions'
    )

    # Carrier-specific water-withdrawal intensity.
    Water = pd.read_excel(
        ASSUMPTION_DIR / "Water_Withdrawal_Intensity_EXPANSE_avg.xlsx",
        usecols='B:C',
        index_col='Carrier'
    )['Water withdrawal (m3/MWh)'].to_dict()

    # Environmental Flow Requirement input.
    EFR = pd.read_excel(ASSUMPTION_DIR/ "EFR_2022.xlsx", usecols='F:G', index_col='ID')

    # Total Renewable Water Resources input.
    TRWR = pd.read_excel(ASSUMPTION_DIR / "TRWR_2022.xlsx", usecols='F:G', index_col='ID')

    # Coastal NUTS2 regions.
    coastal = pd.read_csv(
        ASSUMPTION_DIR / "coastal_NUTS2_2016_on_coast.csv",
        usecols=[0, 1]
    )

    # Country-level marine area and marine protected area shares.
    marine = pd.read_excel(
        ASSUMPTION_DIR / "TP_country_Europe_updated.xlsx",
        usecols="F,G,U",
        index_col='Country_code',
        header=0,
        sheet_name='Table1'
    )

    transmission1 = links.copy()
    transmission2 = lines.copy()


    # Central factor table.
    Factor = pd.read_excel(ASSUMPTION_DIR / "New-assumption-SDG.xlsx", index_col='Carrier')

    Emission_Factor = Factor['Emission Factor'].to_dict()
    Direct_land_use = Factor['Direct land use'].to_dict()
    Regional_Employment_Factor = Factor['Regional Employment Factor'].to_dict()
    Fuel_Employment_Factors = Factor['Fuel Employment Factors'].to_dict()
    DMC_F = Factor['DMC'].to_dict()
    Fuel_Consumption = Factor['Fuel Consumption'].to_dict()
    Heat_Rate = Factor['Heat Rate'].to_dict()

    Renewable_carrier = [
        'onwind', 'solar_roof', 'solar_open', 'biogas', 'woodybiomass',
        'waste', 'offwind', 'large_ror', 'small_hydro', 'geothermal'
    ]

    bus_count = Expanse_N2['bus'].value_counts().to_dict()
    bus_list = Expanse_N2.groupby('bus')['NUTS2'].apply(list)

    # ==================================================================================================
    # SDG 13.2.2 - GHG Net Emissions
    # ==================================================================================================
    generator_p.loc['Total'] = generator_p.sum()
    generator_p = generator_p.iloc[-1:]

    carrier_row = {col: generator.loc[col, 'carrier'] for col in generator_p.columns}
    generator_p.loc['Carrier'] = pd.Series(carrier_row)

    NUTS_row = {col: generator.loc[col, 'NUTS_ID'] for col in generator_p.columns}
    generator_p.loc['NUTS2 ID'] = pd.Series(NUTS_row)

    emission_row = {
        col: generator_p.loc['Total', col] * Emission_Factor[generator_p.loc['Carrier', col]]
        for col in generator_p.columns
    }
    generator_p.loc['Emission'] = pd.Series(emission_row)

    Country_row = {col: generator_p[col]['NUTS2 ID'][:2] for col in generator_p.columns}
    generator_p.loc['country'] = pd.Series(Country_row)

    NUTS_emission = (generator_p.T.groupby('NUTS2 ID')['Emission'].sum() / 1e6).to_frame(name='Emission (Mt CO2)')
    NUTS_emission = NUTS_emission[NUTS_emission.columns[::-1]]
    SDG_13_2_2[scenario] = (generator_p.T.groupby('Carrier')['Emission'].sum() / 1e6)

    # ==================================================================================================
    # SDG 7.2.1 - Renewable Energy Share
    # ==================================================================================================
    for col in generator_p.columns:
        generator_p.loc['Renewable_G', col] = (
            generator_p.loc['Total', col]
            if generator_p.loc['Carrier', col] in Renewable_carrier
            else 0
        )

    hydro = storage_units_p.filter(regex='hydro$').copy()
    hydro.loc['Total'] = hydro.sum()
    hydro = hydro.iloc[-1:]

    a = []
    b = []
    for i in hydro.columns:
        if i[:-6] in bus_list.index:
            for j in bus_list[i[:-6]]:
                a.append(j)
                b.append(1e-6 * hydro[i]['Total'] / len(bus_list[i[:-6]]))

    Hydro_df = pd.DataFrame(b, columns=['Hydro_p'], index=a)

    Total_2 = (generator_p.T.groupby('Carrier')['Renewable_G'].sum() / 1e6).to_frame(name='Renewable')

    total_energy = (generator_p.T.groupby('NUTS2 ID')['Total'].sum() / 1e6).to_frame(name='Gen_p')

    total_energy = total_energy.join(Hydro_df)
    total_energy['Hydro_p'] = total_energy['Hydro_p'].fillna(0)
    total_energy['Total Source (TWh)'] = total_energy['Gen_p'] + total_energy['Hydro_p']

    total_energy = total_energy.join(
        (generator_p.T.groupby('NUTS2 ID')['Renewable_G'].sum() / 1e6).to_frame(name='Renewable Gen (TWh)')
    )
    total_energy['Renewable Source (TWh)'] = total_energy['Renewable Gen (TWh)'] + total_energy['Hydro_p']

    total_energy['Total Source (TWh)'] = pd.to_numeric(total_energy['Total Source (TWh)'], errors='coerce')
    total_energy['Renewable Source (TWh)'] = pd.to_numeric(total_energy['Renewable Source (TWh)'], errors='coerce')

    total_energy['Share of Renewable Source (%)'] = np.divide(
        total_energy['Renewable Source (TWh)'].to_numpy(),
        total_energy['Total Source (TWh)'].to_numpy(),
        out=np.zeros(len(total_energy), dtype=float),
        where=total_energy['Total Source (TWh)'].to_numpy() != 0
    )

    loads_p_set.loc['Total Load (TWh)'] = loads_p_set.sum() / 1e6
    loads_p_set = loads_p_set.iloc[-1:]

    a = []
    b = []
    for i in loads_p_set.columns:
        if i in bus_list.index:
            for j in bus_list[i]:
                a.append(j)
                b.append(loads_p_set[i]['Total Load (TWh)'] / len(bus_list[i]))

    load = pd.DataFrame(b, columns=['Total Load (TWh)'], index=a)
    total_energy = total_energy.join(load)

    link_p0.loc['Total'] = link_p0.sum() / 1e6
    link_p0 = link_p0.iloc[-1:]
    link_p0.loc['Import-ID'] = [links['bus1'][col] for col in link_p0.columns]
    link_p0.loc['Export-ID'] = [links['bus0'][col] for col in link_p0.columns]

    for z in ['Import', 'Export']:
        a = []
        b = []
        for i in link_p0.columns:
            if link_p0[i][z + '-ID'] in bus_list.index:
                for j in bus_list[link_p0[i][z + '-ID']]:
                    a.append(j)
                    b.append(link_p0[i]['Total'] / len(bus_list[link_p0[i][z + '-ID']]))
        if z == 'Import':
            link_I_NUT = pd.DataFrame(b, columns=['link-Imp'], index=a)
        elif z == 'Export':
            link_E_NUT = pd.DataFrame(b, columns=['link-Exp'], index=a)

    lines_p0.loc['Total'] = lines_p0.sum() / 1e6
    lines_p0 = lines_p0.iloc[-1:]

    lines_p0.loc['Export-ID'] = [lines['bus0'][int(col)] for col in lines_p0.columns]
    lines_p0.loc['Import-ID'] = [lines['bus1'][int(col)] for col in lines_p0.columns]

    for z in ['Import', 'Export']:
        a = []
        b = []
        for i in lines_p0.columns:
            if lines_p0[i][z + '-ID'] in bus_list.index:
                for j in bus_list[lines_p0[i][z + '-ID']]:
                    a.append(j)
                    b.append(lines_p0[i]['Total'] / len(bus_list[lines_p0[i][z + '-ID']]))

        if z == 'Import':
            line_I_NUT = pd.DataFrame(b, columns=['lines-Imp'], index=a)
        elif z == 'Export':
            line_E_NUT = pd.DataFrame(b, columns=['lines-Exp'], index=a)

    line_I_NUT = line_I_NUT.groupby(line_I_NUT.index)['lines-Imp'].sum().to_frame(name='Import lines (TWh)')
    line_E_NUT = line_E_NUT.groupby(line_E_NUT.index)['lines-Exp'].sum().to_frame(name='Export lines (TWh)')
    link_E_NUT = link_E_NUT.groupby(link_E_NUT.index)['link-Exp'].sum().to_frame(name='Export link (TWh)')
    link_I_NUT = link_I_NUT.groupby(link_I_NUT.index)['link-Imp'].sum().to_frame(name='Import link (TWh)')

    for i in [line_E_NUT, line_I_NUT, link_E_NUT, link_I_NUT]:
        total_energy = total_energy.join(i)

    total_energy = total_energy.fillna(0)

    total_energy['RES (%)'] = 100 * (
        total_energy['Renewable Source (TWh)']
    ) / total_energy['Total Load (TWh)']

    total_energy['RES (%)'] = total_energy['RES (%)'].mask(
        total_energy['RES (%)'] < 0,
        100 * total_energy['Share of Renewable Source (%)']
    )

    SDG_7_2_1[scenario] = 100 * Total_2['Renewable'] / (total_energy['Total Load (TWh)'].sum())

    # ==================================================================================================
    # SDG 15.3.1 - Land Degradation
    # ==================================================================================================
    generator['Land Use'] = [
        generator['p_nom_opt'][i] * Direct_land_use[generator['carrier'][i]] for i in generator.index ]

    Land = generator[['NUTS_ID', 'Land Use']].copy()

    storage_units['Land Use'] = [
        storage_units['p_nom_opt'][i] * Direct_land_use[storage_units['carrier'][i]] for i in storage_units.index ]

    Land_carrier = generator[['carrier', 'Land Use']].copy()
    Land_carrier = pd.concat([Land_carrier, storage_units[['carrier', 'Land Use']]], axis=0)
    Land_carrier = Land_carrier.groupby('carrier')['Land Use'].sum().to_frame()

    a = []
    b = []
    for i in storage_units.index:
        if storage_units['bus'][i] in bus_list.index:
            for j in bus_list[storage_units['bus'][i]]:
                a.append(j)
                b.append(storage_units['Land Use'][i] / len(bus_list[storage_units['bus'][i]]))

    Land_S = pd.DataFrame(a, columns=['NUTS_ID'])
    Land_S.insert(1, 'Land Use', b)

    Land = pd.concat([Land, Land_S], axis=0)
    Land = Land.groupby('NUTS_ID')['Land Use'].sum().to_frame()
    Land = Land.join(NUTS_Area)
    Land['SDG'] = 100 * Land['Land Use'] / Land['Area-m2']

    SDG_15_3_1[scenario] = 100 * Land_carrier['Land Use'] / (Land['Area-m2'].sum())

    # ==================================================================================================
    # SDG 8.1.1 - GDP Growth
    # ==================================================================================================
    GDP = generator[['p_nom_cur', 'carrier', 'NUTS_ID', 'bus', 'p_nom_opt']].copy()

    cost = (assumptions.query('parameter=="investment"')['value']).to_dict()
    cost['hydro'] = cost.pop('large_dams')
    cost['H2'] = cost.pop('hydrogen')

    life = (assumptions.query('parameter=="lifetime"')['value']).to_dict()
    life['hydro'] = life.pop('large_dams')
    life['H2'] = life.pop('hydrogen')

    GDP['INV_cost'] = [(GDP['p_nom_opt'][i] - GDP['p_nom_cur'][i]) * cost[GDP['carrier'][i]] * 1000 for i in GDP.index]
    GDP['INV per Year'] = [GDP['INV_cost'][i] / life[GDP['carrier'][i]] for i in GDP.index]

    GDP = GDP[['INV per Year', 'NUTS_ID', 'carrier']]

    storage_units['INV_cost'] = [(storage_units['p_nom_opt'][i] - storage_units['p_nom'][i]) * cost[storage_units['carrier'][i]] * 1000 
                                 for i in storage_units.index ]

    storage_units['INV per Year'] = [storage_units['INV_cost'][i] / life[storage_units['carrier'][i]]
                                     for i in storage_units.index ]

    a = []
    b = []
    c = []
    for i in storage_units.index:
        if storage_units['bus'][i] in bus_list.index:
            for j in bus_list[storage_units['bus'][i]]:
                a.append(j)
                b.append(storage_units['INV per Year'][i] / len(bus_list[storage_units['bus'][i]]))
                c.append(storage_units['carrier'][i])

    GDP_S = pd.DataFrame(a, columns=['NUTS_ID'])
    GDP_S.insert(1, 'INV per Year', b)
    GDP_S.insert(2, 'carrier', c)

    GDP = pd.concat([GDP, GDP_S], axis=0)

    transmission1['TW*km'] = transmission1['length'] * (transmission1['p_nom_opt'] - transmission1['p_nom_min']) / 1e6
    transmission2['TW*km'] = transmission2['length'] * (transmission2['p_nom_opt'] - transmission2['s_nom_min']) / 1e6

    transmission1['INV_cost'] = transmission1['TW*km'] * (
        transmission1['underwater_fraction'] * cost['Transmission submarine']
        + (transmission1['underwater_fraction'] - 1) * cost['Transmission overhead']
    ) * 1e6
    transmission2['INV_cost'] = transmission2['TW*km'] * cost['Transmission overhead'] * 1e6

    transmission1['INV_cost per Year'] = transmission1['INV_cost'] / 40
    transmission2['INV_cost per Year'] = transmission2['INV_cost'] / 40

    T = {}
    for x, df in enumerate([transmission1, transmission2]):
        for z in ['0', '1']:
            a = []
            b = []
            c = []
            for i in df.index:
                if df['bus' + z][i] in bus_list.index:
                    for j in bus_list[df['bus' + z][i]]:
                        a.append(j)
                        b.append(0.5 * df['INV_cost per Year'][i] / len(bus_list[df['bus' + z][i]]))
                        c.append('transmission')

            T[str(x + 1) + z] = pd.DataFrame(a, columns=['NUTS_ID'])
            T[str(x + 1) + z].insert(1, 'INV per Year', b)
            T[str(x + 1) + z].insert(2, 'carrier', c)

    for i in T.keys():
        GDP = pd.concat([GDP, T[i]], axis=0)

    GDP_c = (GDP.groupby('carrier')['INV per Year'].sum() / 1e6).to_frame()
    GDP = (GDP.groupby('NUTS_ID')['INV per Year'].sum() / 1e6).to_frame()

    GDP = GDP.join(Pop_N2_2018['2035_N-P'])
    GDP = GDP.join(Pop_N2_2018['Unnamed: 2'])
    GDP.rename(columns={'Unnamed: 2': 'Pop-2018', '2035_N-P': 'Pop-2035'}, inplace=True)
    GDP = GDP.join(GDP_2018[['Elec GDP 18', 'Elec GDP 35']])

    GDP['SDG'] = 100 * (((GDP['INV per Year'] + GDP['Elec GDP 35']) / GDP['Pop-2035']) /
                        (GDP['Elec GDP 18'] / GDP['Pop-2018']) - 1)
    GDP['grow'] = GDP['SDG'] / 18

    SDG_8_1_1[scenario] = [
        (100 * (((GDP['INV per Year'].sum() + GDP['Elec GDP 35'].sum()) / GDP['Pop-2035'].sum()) /
                (GDP['Elec GDP 18'].sum() / GDP['Pop-2018'].sum())) - 100) / 18 ]

    # ==================================================================================================
    # SDG 6.4.2 - Water Stress
    # ==================================================================================================
    NUTS = GDP.index.to_list()

    NUT_Count = pd.DataFrame.from_dict({'Country': [NUTS[i][:2] for i in range(len(NUTS))],'NUTS': NUTS})
    NUT_Count = NUT_Count.groupby('Country')['NUTS'].apply(list).to_frame()
    NUT_Count.insert(1, 'Count', [len(NUT_Count['NUTS'][i]) for i in NUT_Count.index])

    TFWW = generator_p.T[['NUTS2 ID', 'Carrier', 'Total']].copy()
    TFWW['water'] = [TFWW['Total'][i] * Water[TFWW['Carrier'][i]] for i in TFWW.index]

    carrier = TFWW.groupby('Carrier')['water'].sum().to_frame(name='TFWW')
    TFWW = TFWW.groupby('NUTS2 ID')['water'].sum().to_frame(name='TFWW')

    NUT_Count = NUT_Count.join(EFR)
    NUT_Count = NUT_Count.join(TRWR)
    NUT_Count['div'] = 1e9 * (NUT_Count['TRWR'] - NUT_Count['EFR']) / NUT_Count['Count']

    TFWW['Country'] = [TFWW.index[i][:2] for i in range(len(TFWW.index))]
    TFWW['div'] = [NUT_Count['div'][i] for i in TFWW['Country']]
    TFWW['SDG'] = 100 * TFWW['TFWW'] / TFWW['div']

    SDG_6_4_2[scenario] = 100 * carrier['TFWW'] / (TFWW['div'].sum())

    # ==================================================================================================
    # SDG 8.5.2 - Employment
    # ==================================================================================================
    generator['Employment'] = [
        generator['p_nom_opt'][i] * Regional_Employment_Factor[generator['carrier'][i]]
        for i in generator.index
    ]

    Jop = generator[['NUTS_ID', 'carrier', 'bus', 'Employment']].copy()
    Jop = Jop.reset_index()
    Jop = Jop.drop(columns='name')

    e = []
    b = []
    k = []
    l = []
    for i in generator.index:
        if generator['carrier'][i] == 'nuclear':
            k.append(generator['NUTS_ID'][i])
            l.append(generator['carrier'][i])
            b.append(generator['bus'][i])
            e.append(max(0, (generator['p_nom_cur'][i] - generator['p_nom_opt'][i]) * Regional_Employment_Factor[generator['carrier'][i]] * 0.54))

    nuclear_decom = pd.DataFrame(k, columns=['NUTS_ID'])
    nuclear_decom['carrier'] = l
    nuclear_decom['bus'] = b
    nuclear_decom['Employment'] = e
    Jop = pd.concat([Jop, nuclear_decom], axis=0)

    storage_units['Employment'] = [storage_units['p_nom_opt'][i] * Regional_Employment_Factor[storage_units['carrier'][i]] 
                                   for i in storage_units.index ]

    e = []
    b = []
    k = []
    l = []
    for i in range(len(storage_units)):
        if storage_units.iloc[i]['bus'] in bus_list.index:
            for j in range(bus_count[storage_units.iloc[i]['bus']]):
                b.append(storage_units.iloc[i]['bus'])
                k.append(bus_list[storage_units.iloc[i]['bus']][j])
                e.append(storage_units.iloc[i]['Employment'] / bus_count[storage_units.iloc[i]['bus']])
                l.append(storage_units.iloc[i]['carrier'])

    storage_emp = pd.DataFrame(k, columns=['NUTS_ID'])
    storage_emp['carrier'] = l
    storage_emp['bus'] = b
    storage_emp['Employment'] = e

    Jop = pd.concat([Jop, storage_emp], axis=0)

    def employment_fuel(generator_p):
        """
        Convert annual generation into fuel-linked employment, then reallocate jobs spatially.
        """
        generator_p.loc['Employment'] = [
            generator_p[i]['Total'] * Fuel_Employment_Factors[generator_p[i]['Carrier']]
            for i in generator_p.columns
        ]
        j1 = generator_p.T
        Employ = j1.pivot_table(index="NUTS2 ID",columns="Carrier",values="Employment",aggfunc="sum",fill_value=0).sort_index()

        column_add = [Employ.index[i][:2] for i in range(len(Employ.index))]
        Employ.insert(0, 'Country', column_add)

        # Allocation of woodybiomass.
        Sum_Wood = Employ.groupby('Country')['woodybiomass'].sum()
        Wood_import = {ID: pd.read_csv(ASSUMPTION_DIR / f"{ID}_woodybiomass_imports.csv") for ID in ['IT', 'UK', 'DK']}

        for Country_ID in Wood_import.keys():
            for country, fraction in zip(Wood_import[Country_ID]['Country'], Wood_import[Country_ID]['fraction']):
                mask_regions = (Employ.index.str[:2] == country) & (Employ['woodybiomass'] > 0)
                num_regions = mask_regions.sum()
                if num_regions > 0:
                    Employ.loc[mask_regions, 'woodybiomass'] += (Sum_Wood[Country_ID] * fraction) / num_regions
        Employ.loc[Employ['Country'].isin(Wood_import.keys()), 'woodybiomass'] = 0

        gen_p_Current = read_file('Current')[1]
        gen_p_Current.loc['total'] = gen_p_Current.sum()
        gen_p_Current = gen_p_Current.iloc[-1:].T
        gen_p_Current['carrier'] = [i.split()[1] for i in gen_p_Current.index]
        ex_sum_Current = {carrier: gen_p_Current.groupby('carrier')['total'].sum()[carrier] * Fuel_Employment_Factors[carrier] 
                          for carrier in ['coal', 'lignite', 'oil', 'gas']}

        # Coal and lignite extraction jobs.
        total_Coal_Current = ex_sum_Current['coal'] + ex_sum_Current['lignite']
        coal_df = pd.read_csv(ASSUMPTION_DIR / "risk_rating.csv", index_col='NUTS2')
        coal_df['Coal_Type'] = coal_df['Coal_Type'].map({'H': 'coal', 'L': 'lignite'})
        coal_df['ratio'] = coal_df['Jobs'] / coal_df['Jobs'].sum()
        coal_df['Current'] = coal_df['ratio'] * total_Coal_Current
        coal_df['extract_loss'] = 0.0

        total_Coal_scenario = Employ['coal'].sum() + Employ['lignite'].sum()

        remaining_regions = list(coal_df.index)
        remaining_jobs_to_distribute_original = total_Coal_scenario - total_Coal_Current
        remaining_jobs_to_distribute_iteration = remaining_jobs_to_distribute_original

        while ( abs(remaining_jobs_to_distribute_iteration) > 1 / 1000
                and remaining_regions
                and abs(coal_df['extract_loss'].sum()) < abs(remaining_jobs_to_distribute_original) ):
            
            remaining_jobs_to_distribute_iteration = remaining_jobs_to_distribute_original + abs(coal_df['extract_loss'].sum())

            for region in remaining_regions:
                remaining_risk_rate_sum = coal_df.loc[coal_df.index.isin(remaining_regions), 'Risk_Rate'].sum()
                jobs_Current_region = coal_df.loc[region, 'Current']
                risk_rate_ratio = coal_df.at[region, 'Risk_Rate'] / remaining_risk_rate_sum
                change = risk_rate_ratio * remaining_jobs_to_distribute_iteration

                if jobs_Current_region - abs(coal_df.at[region, 'extract_loss'] - abs(change)) < 0.001:
                    coal_df.at[region, 'extract_loss'] = -abs(jobs_Current_region)
                    remaining_regions.remove(region)

                elif abs(coal_df['extract_loss'].sum()) + abs(change) > abs(remaining_jobs_to_distribute_original):
                    coal_df.at[region, 'extract_loss'] -= abs(remaining_jobs_to_distribute_original) - abs(coal_df['extract_loss'].sum())
                    break

                else:
                    coal_df.at[region, 'extract_loss'] -= abs(change)

        coal_df['coal & lignite'] = coal_df['Current'] - abs(coal_df['extract_loss'])
        Employ = Employ.join(coal_df['coal & lignite'])
        Employ[['coal', 'lignite']] = 0
        Employ.fillna({'coal & lignite': 0}, inplace=True)

        # Oil and gas extraction jobs.
        oil_gas_regions = pd.read_csv(ASSUMPTION_DIR / "number_employed_since2016sum_oil_gas_extraction.csv")
        supply_cost = pd.read_csv(ASSUMPTION_DIR / "supply_cost_2021.csv")
        oil_gas_regions['countrycode'] = oil_gas_regions['NUTS2'].str[:2]
        oil_gas_regions = oil_gas_regions.dropna(subset=['countrycode'])

        merged_df = oil_gas_regions.merge(supply_cost, on='countrycode', how='left')
        merged_df = merged_df.dropna(subset=['power_supply_cost'])
        cost_df = merged_df[['NUTS2', 'power_supply_cost', 'Jobs', 'countrycode']].rename(columns={
            'NUTS2': 'NUTS2',
            'mit.sup.cost.nga.pow.1': 'supply_cost',
            'Jobs': 'Jobs',
            'countrycode': 'countrycode' })
        
        cost_df = cost_df[cost_df['Jobs'] > 0]
        rows_to_sum = cost_df[cost_df['NUTS2'].isin(['HR04', 'HR02', 'HR05'])]
        total_jobs = rows_to_sum['Jobs'].sum()
        cost_df.loc[cost_df['NUTS2'] == 'HR04', 'Jobs'] = total_jobs
        cost_df = cost_df[~cost_df['NUTS2'].isin(['HR02', 'HR05'])]
        cost_df.set_index('NUTS2', inplace=True)

        cost_df['Rate'] = cost_df['Jobs'] / cost_df['Jobs'].sum()
        total_oil_Current = ex_sum_Current['oil'] + ex_sum_Current['gas']
        cost_df['Current'] = cost_df['Rate'] * total_oil_Current
        cost_df['extract_loss'] = 0.0
        total_oil_scenario = Employ['oil'].sum() + Employ['gas'].sum()

        remaining_regions = list(cost_df.index)
        remaining_jobs_to_distribute_original = total_oil_scenario - total_oil_Current
        remaining_jobs_to_distribute_iteration = remaining_jobs_to_distribute_original

        while (abs(remaining_jobs_to_distribute_iteration) > 1 / 1000
                and remaining_regions
                and abs(cost_df['extract_loss'].sum()) < abs(remaining_jobs_to_distribute_original) ):
            
            remaining_jobs_to_distribute_iteration = remaining_jobs_to_distribute_original + abs(cost_df['extract_loss'].sum())

            for region in remaining_regions:
                remaining_supply_rate_sum = cost_df.loc[cost_df.index.isin(remaining_regions), 'power_supply_cost'].sum()
                jobs_Current_region = cost_df.loc[region, 'Current']
                supply_rate_ratio = cost_df.at[region, 'power_supply_cost'] / remaining_supply_rate_sum
                change = supply_rate_ratio * remaining_jobs_to_distribute_iteration

                if jobs_Current_region - abs(cost_df.at[region, 'extract_loss'] - abs(change)) < 0.001:
                    cost_df.at[region, 'extract_loss'] = -abs(jobs_Current_region)
                    remaining_regions.remove(region)

                elif abs(cost_df['extract_loss'].sum()) + abs(change) > abs(remaining_jobs_to_distribute_original):
                    cost_df.at[region, 'extract_loss'] -= abs(remaining_jobs_to_distribute_original) - abs(cost_df['extract_loss'].sum())
                    break

                else:
                    cost_df.at[region, 'extract_loss'] -= abs(change)

        cost_df['oil & gas'] = cost_df['Current'] - abs(cost_df['extract_loss'])
        Employ = Employ.join(cost_df['oil & gas'])
        Employ[['oil', 'gas']] = 0
        Employ.fillna({'oil & gas': 0}, inplace=True)

        Employ.drop(['Country'], axis=1, inplace=True)
        Employ['total extraction Jop'] = Employ.sum(axis=1)

        return Employ

    transmission1['TW*km2'] = transmission1['length'] * transmission1['p_nom_opt'] / 1e6
    transmission1['Employment'] = transmission1['TW*km2'] * Regional_Employment_Factor['Transmission']

    e = []
    b = []
    k = []
    l = []
    for i in range(len(transmission1)):
        if transmission1.iloc[i]['bus0'] in bus_list.index:
            for j in range(bus_count[transmission1.iloc[i]['bus0']]):
                b.append(transmission1.iloc[i]['bus0'])
                k.append(bus_list[transmission1.iloc[i]['bus0']][j])
                e.append(0.5 * transmission1.iloc[i]['Employment'] / bus_count[transmission1.iloc[i]['bus0']])
                l.append('transmission')

    T1_emp = pd.DataFrame(k, columns=['NUTS_ID'])
    T1_emp['carrier'] = l
    T1_emp['bus'] = b
    T1_emp['Employment'] = e
    Jop = pd.concat([Jop, T1_emp], axis=0)

    e = []
    b = []
    k = []
    l = []
    for i in range(len(transmission1)):
        if transmission1.iloc[i]['bus1'] in bus_list.index:
            for j in range(bus_count[transmission1.iloc[i]['bus1']]):
                b.append(transmission1.iloc[i]['bus1'])
                k.append(bus_list[transmission1.iloc[i]['bus1']][j])
                e.append(0.5 * transmission1.iloc[i]['Employment'] / bus_count[transmission1.iloc[i]['bus1']])
                l.append('transmission')

    T1_emp = pd.DataFrame(k, columns=['NUTS_ID'])
    T1_emp['carrier'] = l
    T1_emp['bus'] = b
    T1_emp['Employment'] = e
    Jop = pd.concat([Jop, T1_emp], axis=0)

    transmission2['TW*km2'] = transmission2['length'] * transmission2['p_nom_opt'] / 1e6
    transmission2['Employment'] = transmission2['TW*km2'] * Regional_Employment_Factor['Transmission']

    e = []
    b = []
    k = []
    l = []
    for i in range(len(transmission2)):
        if transmission2.iloc[i]['bus0'] in bus_list.index:
            for j in range(bus_count[transmission2.iloc[i]['bus0']]):
                b.append(transmission2.iloc[i]['bus0'])
                k.append(bus_list[transmission2.iloc[i]['bus0']][j])
                e.append(0.5 * transmission2.iloc[i]['Employment'] / bus_count[transmission2.iloc[i]['bus0']])
                l.append('transmission')

    T2_emp = pd.DataFrame(k, columns=['NUTS_ID'])
    T2_emp['carrier'] = l
    T2_emp['bus'] = b
    T2_emp['Employment'] = e
    Jop = pd.concat([Jop, T2_emp], axis=0)

    e = []
    b = []
    k = []
    l = []
    for i in range(len(transmission2)):
        if transmission2.iloc[i]['bus1'] in bus_list.index:
            for j in range(bus_count[transmission2.iloc[i]['bus1']]):
                b.append(transmission2.iloc[i]['bus1'])
                k.append(bus_list[transmission2.iloc[i]['bus1']][j])
                e.append(0.5 * transmission2.iloc[i]['Employment'] / bus_count[transmission2.iloc[i]['bus1']])
                l.append('transmission')

    T2_emp = pd.DataFrame(k, columns=['NUTS_ID'])
    T2_emp['carrier'] = l
    T2_emp['bus'] = b
    T2_emp['Employment'] = e
    Jop = pd.concat([Jop, T2_emp], axis=0)

    extraction_jop = employment_fuel(generator_p)

    Jop2 = Jop.groupby('NUTS_ID')['Employment'].sum().to_frame(name='Other Jop')
    Jop2 = Jop2.join(extraction_jop['total extraction Jop'])
    Jop2['Employment'] = Jop2['total extraction Jop'] + Jop2['Other Jop']

    extraction_carrier = extraction_jop.sum().to_frame(name='total extraction Jop')
    extraction_carrier.loc[['oil', 'gas'], 'total extraction Jop'] = extraction_carrier.at['oil & gas', 'total extraction Jop'] / 2
    extraction_carrier.loc[['coal', 'lignite'], 'total extraction Jop'] = extraction_carrier.at['coal & lignite', 'total extraction Jop'] / 2

    Jop3 = Jop.groupby('carrier')['Employment'].sum().to_frame(name='Other Jop')
    Jop3 = Jop3.join(extraction_carrier['total extraction Jop']).fillna(0)
    Jop3['Employment'] = Jop3['total extraction Jop'] + Jop3['Other Jop']

    Jop2 = Jop2.join(EP_N2_2018['2035_N-E'])
    Jop2 = Jop2.join(LF_N2_2018['2035_N-L'])

    Jop2['SDG'] = 100 * (Jop2['Employment'] / Jop2['2035_N-L'])
    SDG_8_5_2[scenario] = 100 * (Jop3['Employment'] / Jop2['2035_N-L'].sum())

    # ==================================================================================================
    # SDG 12.2.2 - Material
    # ==================================================================================================
    generator['DMC'] = [generator['p_nom_opt'][i] * DMC_F[generator['carrier'][i]] for i in generator.index]
    DMC = generator[['NUTS_ID', 'carrier', 'DMC']].copy()
    DMC = DMC.reset_index(drop=True)

    storage_units['DMC'] = [storage_units['p_nom_opt'][i] * DMC_F[storage_units['carrier'][i]] for i in storage_units.index]

    a = []
    b = []
    c = []
    for i in storage_units.index:
        if storage_units['bus'][i] in bus_list.index:
            for j in bus_list[storage_units['bus'][i]]:
                a.append(j)
                b.append(storage_units['DMC'][i] / len(bus_list[storage_units['bus'][i]]))
                c.append(storage_units['carrier'][i])

    DMC_S = pd.DataFrame(a, columns=['NUTS_ID'])
    DMC_S.insert(1, 'carrier', c)
    DMC_S.insert(2, 'DMC', b)

    DMC = pd.concat([DMC, DMC_S], axis=0)

    transmission1['DMC'] = transmission1['length'] * (
        transmission1['underwater_fraction'] * DMC_F['Transmission submarine']
        + (1 - transmission1['underwater_fraction']) * DMC_F['Transmission overhead']
    )

    transmission2['DMC'] = transmission2['length'] * DMC_F['Transmission overhead']

    T = {}
    for x, df in enumerate([transmission1, transmission2]):
        for z in ['0', '1']:
            a = []
            b = []
            c = []
            for i in df.index:
                if df['bus' + z][i] in bus_list.index:
                    for j in bus_list[df['bus' + z][i]]:
                        a.append(j)
                        b.append(0.5 * df['DMC'][i] / len(bus_list[df['bus' + z][i]]))
                        c.append('Transmission')

            T[str(x + 1) + z] = pd.DataFrame(a, columns=['NUTS_ID'])
            T[str(x + 1) + z].insert(1, 'carrier', c)
            T[str(x + 1) + z].insert(2, 'DMC', b)

    for i in T.keys():
        DMC = pd.concat([DMC, T[i]], axis=0)

    generator_p.loc['fuel'] = [
        generator_p.at['Total', C] * Fuel_Consumption[generator_p.at['Carrier', C]] * Heat_Rate[generator_p.at['Carrier', C]]
        for C in generator_p.columns
    ]
    fuel_consumption = generator_p.T[['NUTS2 ID', 'Carrier', 'fuel']]

    DMC_NUTS2 = (DMC.groupby('NUTS_ID')['DMC'].sum() / 1e9).to_frame('DMC Mton')
    DMC_NUTS2 = DMC_NUTS2.join(fuel_consumption.groupby('NUTS2 ID')['fuel'].sum() / 1e9)
    DMC_NUTS2['total DMC'] = DMC_NUTS2.sum(axis=1)
    DMC_NUTS2 = DMC_NUTS2.join(Pop_N2_2018['2035_N-P'])
    DMC_NUTS2.rename(columns={'2035_N-P': 'Pop-2035'}, inplace=True)

    DMC_NUTS2_b = DMC_NUTS2['total DMC'] * 1e3 / DMC_NUTS2['Pop-2035']

    DMC_carrier = (DMC.groupby('carrier')['DMC'].sum() / 1e9).to_frame('DMC Mton')
    DMC_carrier = DMC_carrier.join(fuel_consumption.groupby('Carrier')['fuel'].sum() / 1e9).fillna(0)
    DMC_carrier['total DMC'] = DMC_carrier.sum(axis=1)
    SDG_12_2_2[scenario] = DMC_carrier['total DMC']

    # ==================================================================================================
    # SDG 14.5.1 - Marine Protected Areas
    # ==================================================================================================
    marine['share'] = marine['MPA_area_km2'] / marine['Marine_area_km2']
    coastal = coastal.groupby('CNTR_CODE')['NUTS_ID'].apply(list)

    offshore_G = generator[['NUTS_ID', 'carrier', 'p_nom_cur', 'p_nom_opt']].query('carrier=="offwind"')
    offshore_G['MPA'] = offshore_G['p_nom_opt'] * 0.25
    offshore_G = offshore_G.groupby('NUTS_ID')['MPA'].sum().to_frame('Marine Area')

    a = []
    b = []
    c = []
    for i in coastal.index:
        if i in marine.index:
            for j in coastal[i]:
                a.append(marine['Marine_area_km2'][i] / len(coastal[i]))
                b.append(marine['share'][i])
                c.append(j)

    marine_MPA = pd.DataFrame(a, index=c, columns=['Marine_area_km2'])
    marine_MPA.insert(1, 'Share', b)
    marine_MPA = marine_MPA.join(offshore_G)
    marine_MPA.fillna(0, inplace=True)

    marine_MPA['SDG'] = 100 * marine_MPA['Marine Area'] * marine_MPA['Share'] / marine_MPA['Marine_area_km2']
    SDG_14_5_1[scenario] = pd.Series(
        (100 * marine_MPA['Marine Area'] * marine_MPA['Share']).sum() / marine_MPA['Marine_area_km2'].sum(),
        name='Marine Area'
    )

    Marine_SDG = pd.DataFrame(index=NUTS).join(marine_MPA['SDG'])

    # ==================================================================================================
    # SDG 9.4.1 - CO2 emission per GDP
    # ==================================================================================================
    emission_GDP = NUTS_emission.copy()
    GDP['Inv'] = GDP['INV per Year'] + GDP['Elec GDP 35']
    emission_GDP = emission_GDP.join(GDP['Inv'])
    emission_GDP['SDG'] = 1e3 * emission_GDP['Emission (Mt CO2)'] / emission_GDP['Inv']

    Em_GDP_Euro = SDG_13_2_2[scenario].to_frame().copy()
    Em_GDP_Euro['Emission'] = pd.to_numeric(Em_GDP_Euro['Emission']).fillna(0)
    SDG_9_4_1[scenario] = 1e3 * Em_GDP_Euro['Emission'].div(GDP['Inv'].sum())
    
    # ==================================================================================================
    # SDG 7.b - Expand and upgrade energy services
    # ==================================================================================================
    RE_capacity = generator.query('carrier in @Renewable_carrier')[['NUTS_ID', 'carrier', 'p_nom_opt']].copy()
    RE_capacity.rename(columns={'p_nom_opt': 'RE Capacity (MW)'}, inplace=True)

    hydro_cap = storage_units.query('carrier=="hydro"')[['bus', 'carrier', 'p_nom_opt']].copy()

    a = []
    b = []
    c = []
    for i in hydro_cap.index:
        if hydro_cap.at[i, 'bus'] in bus_list.index:
            for j in bus_list[hydro_cap.at[i, 'bus']]:
                a.append(j)
                b.append(hydro_cap.at[i, 'p_nom_opt'] / len(bus_list[hydro_cap.at[i, 'bus']]))
                c.append(hydro_cap.at[i, 'carrier'])

    Hydro_cap_NUTS = pd.DataFrame(a, columns=['NUTS_ID'])
    Hydro_cap_NUTS.insert(1, 'carrier', c)
    Hydro_cap_NUTS.insert(2, 'RE Capacity (MW)', b)

    RE_capacity = pd.concat([RE_capacity, Hydro_cap_NUTS], axis=0)

    RE_capacity_NUTS = RE_capacity.groupby('NUTS_ID')['RE Capacity (MW)'].sum().to_frame()
    RE_capacity_NUTS = RE_capacity_NUTS.join(Pop_N2_2018['2035_N-P'])
    RE_capacity_NUTS.rename(columns={'2035_N-P': 'Pop-2035'}, inplace=True)

    RE_capacity_NUTS['RE Capacity (MW)'] = pd.to_numeric(RE_capacity_NUTS['RE Capacity (MW)'], errors='coerce').fillna(0)
    RE_capacity_NUTS['Pop-2035'] = pd.to_numeric(RE_capacity_NUTS['Pop-2035'], errors='coerce')

    num = 1e3 * RE_capacity_NUTS['RE Capacity (MW)'].to_numpy(dtype=float)
    den = RE_capacity_NUTS['Pop-2035'].to_numpy(dtype=float)

    RE_capacity_NUTS['SDG'] = np.divide(
        num,
        den,
        out=np.zeros(len(RE_capacity_NUTS), dtype=float),
        where=(~np.isnan(den)) & (den != 0)
    )

    RE_capacity_carrier = RE_capacity.groupby('carrier')['RE Capacity (MW)'].sum().to_frame(name='RE Capacity (MW)')
    RE_capacity_carrier.loc['Total renewable', 'RE Capacity (MW)'] = RE_capacity_carrier['RE Capacity (MW)'].sum()

    SDG_7_b[scenario] = 1e3 * RE_capacity_carrier['RE Capacity (MW)'] / Pop_N2_2018['2035_N-P'].sum()
    SDG_9_4_1[scenario] = 1e3 * Em_GDP_Euro['Emission'].div(GDP['Inv'].sum())

    # ==================================================================================================
    # SDG 10.2 - Jobs per 100,000 people
    # ==================================================================================================
    Inclusion_jobs = Jop2[['Employment']].copy()
    Inclusion_jobs = Inclusion_jobs.join(Pop_N2_2018['2035_N-P'])
    Inclusion_jobs.rename(columns={'2035_N-P': 'Pop-2035'}, inplace=True)

    Inclusion_jobs['Employment'] = pd.to_numeric(Inclusion_jobs['Employment'], errors='coerce').fillna(0)
    Inclusion_jobs['Pop-2035'] = pd.to_numeric(Inclusion_jobs['Pop-2035'], errors='coerce')

    num = 100000 * Inclusion_jobs['Employment'].to_numpy(dtype=float)
    den = Inclusion_jobs['Pop-2035'].to_numpy(dtype=float)

    Inclusion_jobs['SDG'] = np.divide(
        num,
        den,
        out=np.zeros(len(Inclusion_jobs), dtype=float),
        where=(~np.isnan(den)) & (den != 0)
    )

    Inclusion_carrier = Jop3['Employment'].to_frame(name='Employment')
    Inclusion_carrier.loc['Total jobs', 'Employment'] = Inclusion_carrier['Employment'].sum()

    SDG_10_2[scenario] = 100000 * Inclusion_carrier['Employment'] / pd.to_numeric(Pop_N2_2018['2035_N-P'], errors='coerce').sum()

    # ==================================================================================================
    # SDG 10.4 - Jobs per €1bn GDP
    # ==================================================================================================
    Salary_GDP=Inclusion_jobs[['Employment']].copy()

    GDP_proxy=(GDP['INV per Year']+GDP['Elec GDP 35']).to_frame(name='GDP proxy (M€)')
    Salary_GDP=Salary_GDP.join(GDP_proxy)

    Salary_GDP = Salary_GDP.join(
    Wages_2035[["Projected wage 2035 (€ in 2024 prices)"]]
    )

    Salary_GDP = Salary_GDP.rename(
    columns={"Projected wage 2035 (€ in 2024 prices)": "Wage 2035 (€)" })

    Salary_GDP["Salary expenditure 2035 (M€)"] = ( Salary_GDP["Employment"] * Salary_GDP["Wage 2035 (€)"] / 1_000_000 )
 
    salary_num = ( 100* Salary_GDP["Salary expenditure 2035 (M€)"].to_numpy(dtype=float)) 

    gdp_den = (Salary_GDP["GDP proxy (M€)"].to_numpy(dtype=float) )

    Salary_GDP["SDG"] = np.divide(
    salary_num,
    gdp_den,
    out=np.zeros(len(Salary_GDP), dtype=float),
    where=(~np.isnan(gdp_den)) & (gdp_den != 0)
    )

    SDG_10_4[scenario]=[100*(Salary_GDP["Salary expenditure 2035 (M€)"].sum()/pd.to_numeric(GDP_proxy['GDP proxy (M€)'], errors='coerce').sum())]

    # ==================================================================================================
    # SDG 17.3 - Additional renewable investment mobilisation intensity
    # ==================================================================================================
    reference_scenario = 'Current'
    generator_ref, generator_p_ref, loads_p_set_ref, links_ref, link_p0_ref, lines_ref, lines_p0_ref, storage_units_ref, storage_units_p_ref = read_file(reference_scenario)

    RE_inv_NUTS, RE_inv_carrier = renewable_investment_data(generator, storage_units, bus_list, cost, life, Renewable_carrier)
    RE_inv_ref_NUTS, RE_inv_ref_carrier = renewable_investment_data(generator_ref, storage_units_ref, bus_list, cost, life, Renewable_carrier)

    Investment_mob = pd.DataFrame(index= NUTS_emission.index)
    Investment_mob = Investment_mob.join(RE_inv_NUTS)
    Investment_mob = Investment_mob.join(RE_inv_ref_NUTS.rename(columns={'RE Investment (M€/yr)': 'Reference RE Investment (M€/yr)'}))
    Investment_mob = Investment_mob.fillna(0)

    Investment_mob['Delta Investment (M€/yr)'] = Investment_mob['RE Investment (M€/yr)'] - Investment_mob['Reference RE Investment (M€/yr)']
    Investment_mob['Delta Investment (M€/yr)'] = Investment_mob['Delta Investment (M€/yr)'].mask(Investment_mob['Delta Investment (M€/yr)'] < 0, 0)

    Investment_mob = Investment_mob.join(GDP_2018['Elec GDP 35'])
    Investment_mob.rename(columns={'Elec GDP 35': 'Elec GDP-2035 (M€)'}, inplace=True)

    Investment_mob['Delta Investment (M€/yr)'] = pd.to_numeric(Investment_mob['Delta Investment (M€/yr)'], errors='coerce').fillna(0)
    Investment_mob['Elec GDP-2035 (M€)'] = pd.to_numeric(Investment_mob['Elec GDP-2035 (M€)'], errors='coerce')

    num = Investment_mob['Delta Investment (M€/yr)'].to_numpy(dtype=float)
    den = Investment_mob['Elec GDP-2035 (M€)'].to_numpy(dtype=float)

    Investment_mob['SDG'] = np.divide(
        num,
        den,
        out=np.zeros(len(Investment_mob), dtype=float),
        where=(~np.isnan(den)) & (den != 0)
    )

    Investment_mob_carrier = RE_inv_carrier.join( RE_inv_ref_carrier.rename(columns={'RE Investment (M€/yr)': 'Reference RE Investment (M€/yr)'}),     how='outer' ).fillna(0)

    Investment_mob_carrier['Delta Investment (M€/yr)'] = Investment_mob_carrier['RE Investment (M€/yr)'] - Investment_mob_carrier['Reference RE Investment (M€/yr)']
    Investment_mob_carrier['Delta Investment (M€/yr)'] = Investment_mob_carrier['Delta Investment (M€/yr)'].mask(Investment_mob_carrier['Delta Investment (M€/yr)'] < 0, 0)
    Investment_mob_carrier.loc['Total renewable', 'Delta Investment (M€/yr)'] = Investment_mob_carrier['Delta Investment (M€/yr)'].sum()

    SDG_17_3[scenario] = Investment_mob_carrier['Delta Investment (M€/yr)'] / pd.to_numeric(GDP_2018['Elec GDP 35'], errors='coerce').sum()

    # ==================================================================================================
    # SDG 9.5 - Share of electricity from advanced low-carbon technologies
    # ==================================================================================================
    Advanced_carrier = ['offwind', 'geothermal', 'solar_roof', 'solar_open', "battery",'onwind', 'H2']

    Adv_gen = generator_p.T[['NUTS2 ID', 'Carrier', 'Total']].copy()
    Adv_gen['Total Gen (TWh)'] = pd.to_numeric(Adv_gen['Total'], errors='coerce').fillna(0) / 1e6
    Adv_gen['Advanced Gen (TWh)'] = np.where(Adv_gen['Carrier'].isin(Advanced_carrier), Adv_gen['Total Gen (TWh)'], 0)

    storage_pos = storage_units_p.clip(lower=0).copy()
    storage_pos.loc['Total'] = storage_pos.sum() / 1e6
    storage_pos = storage_pos.iloc[-1:]

    storage_pos.loc['Carrier'] = [storage_units.at[i, 'carrier'] for i in storage_pos.columns]
    storage_pos.loc['Bus'] = [storage_units.at[i, 'bus'] for i in storage_pos.columns]

    a = []
    b = []
    c = []
    for i in storage_pos.columns:
        if storage_pos.at['Bus', i] in bus_list.index:
            for j in bus_list[storage_pos.at['Bus', i]]:
                a.append(j)
                b.append(storage_pos.at['Total', i] / len(bus_list[storage_pos.at['Bus', i]]))
                c.append(storage_pos.at['Carrier', i])

    Storage_gen_NUTS = pd.DataFrame(a, columns=['NUTS_ID'])
    Storage_gen_NUTS.insert(1, 'Carrier', c)
    Storage_gen_NUTS.insert(2, 'Storage Gen (TWh)', b)

    Total_gen_NUTS = Adv_gen.groupby('NUTS2 ID')['Total Gen (TWh)'].sum().to_frame(name='Generator Gen (TWh)')
    Advanced_gen_NUTS = Adv_gen.groupby('NUTS2 ID')['Advanced Gen (TWh)'].sum().to_frame(name='Advanced Generator Gen (TWh)')

    Total_storage_NUTS = Storage_gen_NUTS.groupby('NUTS_ID')['Storage Gen (TWh)'].sum().to_frame(name='Storage Gen (TWh)')
    Advanced_storage_NUTS = ( Storage_gen_NUTS.query('Carrier in @Advanced_carrier')
                             .groupby('NUTS_ID')['Storage Gen (TWh)'].sum().to_frame(name='Advanced Storage Gen (TWh)')  )

    Tech_proxy = pd.DataFrame(index= NUTS_emission.index)
    Tech_proxy = Tech_proxy.join(Total_gen_NUTS)
    Tech_proxy = Tech_proxy.join(Advanced_gen_NUTS)
    Tech_proxy = Tech_proxy.join(Total_storage_NUTS)
    Tech_proxy = Tech_proxy.join(Advanced_storage_NUTS)
    Tech_proxy = Tech_proxy.fillna(0)

    Tech_proxy['Total Electricity (TWh)'] = Tech_proxy['Generator Gen (TWh)'] + Tech_proxy['Storage Gen (TWh)']
    Tech_proxy['Advanced Electricity (TWh)'] = Tech_proxy['Advanced Generator Gen (TWh)'] + Tech_proxy['Advanced Storage Gen (TWh)']

    num = 100 * Tech_proxy['Advanced Electricity (TWh)'].to_numpy(dtype=float)
    den = Tech_proxy['Total Electricity (TWh)'].to_numpy(dtype=float)

    Tech_proxy['SDG'] = np.divide(
        num,
        den,
        out=np.zeros(len(Tech_proxy), dtype=float),
        where=den != 0
    )

    Adv_gen_carrier = (Adv_gen.query('Carrier in @Advanced_carrier').groupby('Carrier')['Total Gen (TWh)'].sum()
        .to_frame(name='Generator Gen (TWh)')
    )

    Adv_storage_carrier = (Storage_gen_NUTS.query('Carrier in @Advanced_carrier').groupby('Carrier')['Storage Gen (TWh)'].sum().to_frame(name='Storage Gen (TWh)'))

    Tech_proxy_carrier = Adv_gen_carrier.join(Adv_storage_carrier, how='outer').fillna(0)
    Tech_proxy_carrier['Advanced Electricity (TWh)'] = Tech_proxy_carrier['Generator Gen (TWh)'] + Tech_proxy_carrier['Storage Gen (TWh)']
    Tech_proxy_carrier.loc['Total advanced', 'Advanced Electricity (TWh)'] = Tech_proxy_carrier['Advanced Electricity (TWh)'].sum()

    Total_electricity_Europe = Tech_proxy['Total Electricity (TWh)'].sum()
    SDG_9_5[scenario] = 100 * Tech_proxy_carrier['Advanced Electricity (TWh)'] / Total_electricity_Europe

    # ==================================================================================================
    # SDG 7.1 - Clean electricity per household
    # ==================================================================================================
    GDP_2018['Unnamed: 2'] = pd.to_numeric(GDP_2018['Unnamed: 2'], errors='coerce')
    GDP_2018['Rate'] = pd.to_numeric(GDP_2018['Rate'], errors='coerce')
    GDP_2018['GDP 35'] = GDP_2018['Unnamed: 2'] * GDP_2018['Rate']

    HH_N2 = pd.read_excel(ASSUMPTION_DIR / "Household_NUTS2.xlsx",sheet_name='Sheet 1',skiprows=10,index_col='GEO (Codes)',usecols="A:C",nrows=359)
    HH_N2 = HH_N2.apply(pd.to_numeric, errors='coerce')
    HH_N2.rename(columns={'Unnamed: 2': 'Households'}, inplace=True)

    Clean_carrier = ['solar_roof']

    for col in generator_p.columns:
        generator_p.loc['Clean_G', col] = (generator_p.loc['Total', col] 
                                           if generator_p.loc['Carrier', col] in Clean_carrier else 0)

    Clean_2 = (generator_p.T.groupby('Carrier')['Clean_G'].sum() / 1e6).to_frame(name='Clean')
    clean_energy = (generator_p.T.groupby('NUTS2 ID')['Clean_G'].sum() / 1e6).to_frame(name='Clean Source (TWh)')
    clean_energy['Clean Source (TWh)'] = pd.to_numeric(clean_energy['Clean Source (TWh)'], errors='coerce').fillna(0)
    clean_energy['Clean useful energy (TWh)'] = clean_energy['Clean Source (TWh)']

    clean_energy = clean_energy.join(HH_N2['Households'])
    clean_energy['Households'] = pd.to_numeric(clean_energy['Households'], errors='coerce')

    num = (1e6 * clean_energy['Clean useful energy (TWh)'].to_numpy(dtype=float)) * 0.5
    den = clean_energy['Households'].to_numpy(dtype=float)

    clean_energy['SDG'] = np.divide(
        num,
        den,
        out=np.zeros(len(clean_energy), dtype=float),
        where=(~np.isnan(den)) & (den != 0)
    )

    Clean_2.loc['Total clean', 'Clean'] = Clean_2['Clean'].sum()
    SDG_7_1[scenario] = 1e6 * Clean_2['Clean'] / pd.to_numeric(HH_N2['Households'], errors='coerce').sum()

    # ==================================================================================================
    # SDG 3.9 - Direct PM2.5 emissions
    # ==================================================================================================
    PM25_Eff = {
        'biogas': 41.0,
        'coal': 42.5,
        'gas': 58.5,
        'lignite': 37.5,
        'oil': 35.0,
        'waste': 35.5,
        'woodybiomass': 37.0
    }

    PM25_Heat_Rate = {k: 3.6 / (v / 100) for k, v in PM25_Eff.items()}

    PM25_Factor = {
        'biogas': 5.0,
        'coal': 5.2,
        'gas': 0.2,
        'lignite': 3.2,
        'oil': 19.3,
        'waste': 10.0,
        'woodybiomass': 133.0
    }

    PM25_carrier_list = list(PM25_Factor.keys())

    for col in generator_p.columns:
        carrier = generator_p.loc['Carrier', col]
        gen_total = pd.to_numeric(generator_p.loc['Total', col], errors='coerce')

        if carrier in PM25_carrier_list and pd.notna(gen_total):
            generator_p.loc['PM25 Fuel Input (GJ)', col] = gen_total * PM25_Heat_Rate[carrier]
            generator_p.loc['PM25 Emission (t)', col] = generator_p.loc['PM25 Fuel Input (GJ)', col] * PM25_Factor[carrier] / 1e6
        else:
            generator_p.loc['PM25 Fuel Input (GJ)', col] = 0
            generator_p.loc['PM25 Emission (t)', col] = 0

    PM25_NUTS = (generator_p.T.groupby('NUTS2 ID')['PM25 Emission (t)'].sum().to_frame(name='Direct PM2.5 (t/year)'))

    PM25_carrier = (generator_p.T.query('Carrier in @PM25_carrier_list').groupby('Carrier')['PM25 Emission (t)'].sum().to_frame(name='Direct PM2.5 (t/year)') )

    PM25_carrier.loc['Total direct PM2.5', 'Direct PM2.5 (t/year)'] = PM25_carrier['Direct PM2.5 (t/year)'].sum()
    SDG_3_9[scenario] = PM25_carrier['Direct PM2.5 (t/year)']

    # ==================================================================================================
    # SDG 12.c - Fossil-subsidy exposure per GDP
    # ==================================================================================================
    Subsidy_Rate = {'oil': 8.88, 'gas': 13.54, 'coal': 6.40, 'lignite': 6.40}
    Subsidy_carrier_list = list(Subsidy_Rate.keys())

    for col in generator_p.columns:
        carrier = generator_p.loc['Carrier', col]
        gen_total = pd.to_numeric(generator_p.loc['Total', col], errors='coerce')

        if carrier in Subsidy_carrier_list and pd.notna(gen_total):
            generator_p.loc['Subsidized fuel use (MWh)', col] = gen_total * Fuel_Consumption[carrier] * Heat_Rate[carrier]
            generator_p.loc['Subsidy exposure (M€)', col] = generator_p.loc['Subsidized fuel use (MWh)', col] * Subsidy_Rate[carrier] / 1e6
        else:
            generator_p.loc['Subsidized fuel use (MWh)', col] = 0
            generator_p.loc['Subsidy exposure (M€)', col] = 0

    Subsidy_NUTS = (generator_p.T.groupby('NUTS2 ID')['Subsidy exposure (M€)'].sum().to_frame(name='Fossil subsidy exposure (M€/year)'))

    Subsidy_proxy = pd.DataFrame(index= NUTS_emission.index)
    Subsidy_proxy = Subsidy_proxy.join(Subsidy_NUTS)
    Subsidy_proxy = Subsidy_proxy.join(GDP_2018['GDP 35'])
    Subsidy_proxy.rename(columns={'GDP 35': 'GDP-2035 (M€)'}, inplace=True)
    Subsidy_proxy = Subsidy_proxy.fillna(0)

    Subsidy_proxy['Fossil subsidy exposure (M€/year)'] = pd.to_numeric(Subsidy_proxy['Fossil subsidy exposure (M€/year)'], errors='coerce').fillna(0)
    Subsidy_proxy['GDP-2035 (M€)'] = pd.to_numeric(Subsidy_proxy['GDP-2035 (M€)'], errors='coerce')

    num = Subsidy_proxy['Fossil subsidy exposure (M€/year)'].to_numpy(dtype=float)
    den = Subsidy_proxy['GDP-2035 (M€)'].to_numpy(dtype=float)

    Subsidy_proxy['SDG'] = np.divide(
        num,
        den,
        out=np.zeros(len(Subsidy_proxy), dtype=float),
        where=(~np.isnan(den)) & (den != 0)
    )

    Subsidy_carrier = (generator_p.T.query('Carrier in @Subsidy_carrier_list').groupby('Carrier')['Subsidy exposure (M€)'].sum().to_frame(name='Fossil subsidy exposure (M€/year)') )

    Subsidy_carrier.loc['Total fossil subsidy exposure', 'Fossil subsidy exposure (M€/year)'] = Subsidy_carrier['Fossil subsidy exposure (M€/year)'].sum()
    SDG_12_c[scenario] = Subsidy_carrier['Fossil subsidy exposure (M€/year)'] / pd.to_numeric(GDP_2018['GDP 35'], errors='coerce').sum()

    # ==================================================================================================
    # SDG 11.6 - Direct PM2.5 emissions per capita
    # ==================================================================================================
    PM25_pc = pd.DataFrame(index= NUTS_emission.index)
    PM25_pc = PM25_pc.join(PM25_NUTS)
    PM25_pc = PM25_pc.join(Pop_N2_2018['2035_N-P'])
    PM25_pc.rename(columns={'2035_N-P': 'Pop-2035'}, inplace=True)

    PM25_pc['Direct PM2.5 (t/year)'] = pd.to_numeric(PM25_pc['Direct PM2.5 (t/year)'], errors='coerce').fillna(0)
    PM25_pc['Pop-2035'] = pd.to_numeric(PM25_pc['Pop-2035'], errors='coerce')

    num = 1e3 * PM25_pc['Direct PM2.5 (t/year)'].to_numpy(dtype=float)
    den = PM25_pc['Pop-2035'].to_numpy(dtype=float)

    PM25_pc['SDG'] = np.divide(
        num,
        den,
        out=np.zeros(len(PM25_pc), dtype=float),
        where=(~np.isnan(den)) & (den != 0)
    )

    SDG_11_6[scenario] = 1e3 * PM25_carrier['Direct PM2.5 (t/year)'] / pd.to_numeric(Pop_N2_2018['2035_N-P'], errors='coerce').sum()

    # ==================================================================================================
    # SDG 14.3 - CO2 leverage from additional renewable generation
    # ==================================================================================================
    EF_CO2 = pd.read_excel(ASSUMPTION_DIR / "EF_CO2.xlsx")
    EF_CO2 = EF_CO2[['country', 'g CO2/kWh']].copy()
    EF_CO2['g CO2/kWh'] = pd.to_numeric(EF_CO2['g CO2/kWh'], errors='coerce')
    EF_CO2 = EF_CO2.drop_duplicates(subset='country').set_index('country')

    Country2NUTS2 = pd.read_excel(ASSUMPTION_DIR / "Country2NUTS2.xlsx")
    Country2NUTS2 = Country2NUTS2[['NUTS2', 'country']].copy()
    Country2NUTS2 = Country2NUTS2.drop_duplicates(subset='NUTS2').set_index('NUTS2')

    reference_scenario = 'Current'
    generator_ref, generator_p_ref, loads_p_set_ref, links_ref, link_p0_ref, lines_ref, lines_p0_ref, storage_units_ref, storage_units_p_ref = read_file(reference_scenario)

    RE_gen_NUTS = renewable_generation_nuts(generator, generator_p, storage_units_p, bus_list, Renewable_carrier)
    RE_gen_ref_NUTS = renewable_generation_nuts(generator_ref, generator_p_ref, storage_units_p_ref, bus_list, Renewable_carrier)

    CO2_leverage = pd.DataFrame(index=Country2NUTS2.index)
    CO2_leverage = CO2_leverage.join(Country2NUTS2['country'])
    CO2_leverage = CO2_leverage.join(RE_gen_NUTS)
    CO2_leverage = CO2_leverage.join(RE_gen_ref_NUTS.rename(columns={'Renewable Source (TWh)': 'Reference Renewable Source (TWh)'}) )
    CO2_leverage = CO2_leverage.fillna(0)

    CO2_leverage['Delta RE (TWh)'] = CO2_leverage['Renewable Source (TWh)'] - CO2_leverage['Reference Renewable Source (TWh)']

    EU27_EF = pd.to_numeric(EF_CO2.at['EU27', 'g CO2/kWh'], errors='coerce')

    CO2_leverage['EF CO2 (g/kWh)'] = CO2_leverage['country'].map(EF_CO2['g CO2/kWh'])
    CO2_leverage['EF CO2 (g/kWh)'] = pd.to_numeric(CO2_leverage['EF CO2 (g/kWh)'], errors='coerce').fillna(EU27_EF)

    CO2_leverage['Delta RE (TWh)'] = pd.to_numeric(CO2_leverage['Delta RE (TWh)'], errors='coerce').fillna(0)
    CO2_leverage['EF CO2 (g/kWh)'] = pd.to_numeric(CO2_leverage['EF CO2 (g/kWh)'], errors='coerce').fillna(0)

    CO2_leverage['SDG'] = 1000 * CO2_leverage['Delta RE (TWh)'] * CO2_leverage['EF CO2 (g/kWh)']

    CO2_country = CO2_leverage.groupby('country')['SDG'].sum().to_frame(name='CO2 leverage (t/year)')
    CO2_country.loc['Total Europe', 'CO2 leverage (t/year)'] = CO2_country['CO2 leverage (t/year)'].sum()

    SDG_14_3[scenario] = CO2_country['CO2 leverage (t/year)']

    # ==================================================================================================
    # SDG 11.3 - Renewable capacity intensity over built-up land
    # ==================================================================================================
    A_art = pd.read_excel(ASSUMPTION_DIR / "A_artificial_imputed_by_population.xlsx",sheet_name='Sheet 1',skiprows=10,index_col='GEO (Codes)',usecols="A:C")
    A_art = A_art.apply(pd.to_numeric, errors='coerce')
    A_art['A_art (km2)'] = A_art.iloc[:, 1]

    RE_cap_built = generator.query('carrier in @Renewable_carrier')[['NUTS_ID', 'carrier', 'p_nom_opt']].copy()
    RE_cap_built.rename(columns={'p_nom_opt': 'RE Capacity (MW)'}, inplace=True)

    hydro_cap_built = storage_units.query('carrier=="hydro"')[['bus', 'carrier', 'p_nom_opt']].copy()

    a = []
    b = []
    c = []
    for i in hydro_cap_built.index:
        if hydro_cap_built.at[i, 'bus'] in bus_list.index:
            for j in bus_list[hydro_cap_built.at[i, 'bus']]:
                a.append(j)
                b.append(hydro_cap_built.at[i, 'p_nom_opt'] / len(bus_list[hydro_cap_built.at[i, 'bus']]))
                c.append(hydro_cap_built.at[i, 'carrier'])

    Hydro_cap_built_NUTS = pd.DataFrame(a, columns=['NUTS_ID'])
    Hydro_cap_built_NUTS.insert(1, 'carrier', c)
    Hydro_cap_built_NUTS.insert(2, 'RE Capacity (MW)', b)

    RE_cap_built = pd.concat([RE_cap_built, Hydro_cap_built_NUTS], axis=0)

    RE_cap_built_NUTS = RE_cap_built.groupby('NUTS_ID')['RE Capacity (MW)'].sum().to_frame(name='RE Capacity (MW)')
    RE_cap_built_NUTS = RE_cap_built_NUTS.join(A_art['A_art (km2)'])

    RE_cap_built_NUTS['RE Capacity (MW)'] = pd.to_numeric(RE_cap_built_NUTS['RE Capacity (MW)'], errors='coerce').fillna(0)
    RE_cap_built_NUTS['A_art (km2)'] = pd.to_numeric(RE_cap_built_NUTS['A_art (km2)'], errors='coerce')

    num = RE_cap_built_NUTS['RE Capacity (MW)'].to_numpy(dtype=float)
    den = RE_cap_built_NUTS['A_art (km2)'].to_numpy(dtype=float)

    RE_cap_built_NUTS['SDG'] = np.divide(
        num,
        den,
        out=np.zeros(len(RE_cap_built_NUTS), dtype=float),
        where=(~np.isnan(den)) & (den != 0)
    )

    RE_cap_built_carrier = RE_cap_built.groupby('carrier')['RE Capacity (MW)'].sum().to_frame(name='RE Capacity (MW)')
    RE_cap_built_carrier.loc['Total renewable', 'RE Capacity (MW)'] = RE_cap_built_carrier['RE Capacity (MW)'].sum()

    SDG_11_3[scenario] = RE_cap_built_carrier['RE Capacity (MW)'] / pd.to_numeric(A_art['A_art (km2)'], errors='coerce').sum()

    # ==================================================================================================

    print(scenario, 'scenario : DONE')

    # ==================================================================================================
    # SAVE OUTPUTS
    # ==================================================================================================
    Out_folder1 = OUTPUT_DIR
    Out_folder = OUTPUT_DIR / scenario
    Out_folder.mkdir(parents=True, exist_ok=True)

    # Per-scenario NUTS2 exports.
    NUTS_emission.to_excel(Out_folder / "SDG_13.2.2-NUT2.xlsx", header=[f'SDG_13.2.2-{scenario}'])
    total_energy['RES (%)'].to_excel(Out_folder / "SDG_7.2.1-NUT2.xlsx", header=[f'SDG_7.2.1-{scenario}'])
    Land['SDG'].to_excel(Out_folder / "SDG_15.3.1-NUT2.xlsx", header=[f'SDG_15.3.1-{scenario}'])
    GDP['grow'].to_excel(Out_folder / "SDG_8.1.1-NUT2.xlsx", header=[f'SDG_8.1.1-{scenario}'])
    TFWW['SDG'].to_excel(Out_folder / "SDG_6.4.2-NUT2.xlsx", header=[f'SDG_6.4.2-{scenario}'])
    Jop2['SDG'].to_excel(Out_folder / "SDG_8.5.2-NUT2.xlsx", sheet_name='NUTS2', header=[f'SDG_8.5.2-{scenario}'])
    DMC_NUTS2['total DMC'].to_excel(Out_folder / "SDG_12.2.2-a-NUT2.xlsx", header=[f'SDG_12.2.2-a-{scenario}'])
    DMC_NUTS2_b.to_excel(Out_folder / "SDG_12.2.2-b-NUT2.xlsx", header=[f'SDG_12.2.2-b-{scenario}'])
    Marine_SDG.to_excel(Out_folder / "SDG_14.5.1-NUT2.xlsx", header=[f'SDG_14.5.1-{scenario}'])
    emission_GDP['SDG'].to_excel(Out_folder / "SDG_9.4.1-NUT2.xlsx", header=[f'SDG_9.4.1-{scenario}'])
    RE_capacity_NUTS['SDG'].to_excel(Out_folder / "SDG_7.b-NUT2.xlsx", header=[f'SDG_7.b-{scenario}'])
    Inclusion_jobs['SDG'].to_excel(Out_folder / "SDG_10.2-NUT2.xlsx", header=[f'SDG_10.2-{scenario}'])
    Salary_GDP["SDG"].to_excel(Out_folder / "SDG_10.4-NUT2.xlsx", header=[f'SDG_10.4-{scenario}'])
    Investment_mob['SDG'].to_excel(Out_folder / "SDG_17.3-NUT2.xlsx", header=[f'SDG_17.3-{scenario}'])
    Tech_proxy['SDG'].to_excel(Out_folder / "SDG_9.5-NUT2.xlsx", header=[f'SDG_9.5-{scenario}'])
    clean_energy['SDG'].to_excel(Out_folder / "SDG_7.1-NUT2.xlsx", header=[f'SDG_7.1-{scenario}'])
    PM25_NUTS['Direct PM2.5 (t/year)'].to_excel(Out_folder / "SDG_3.9-NUT2.xlsx", header=[f'SDG_3.9-{scenario}'])
    Subsidy_proxy['SDG'].to_excel(Out_folder / "SDG_12.c-NUT2.xlsx", header=[f'SDG_12.c-{scenario}'])
    PM25_pc['SDG'].to_excel(Out_folder / "SDG_11.6-NUT2.xlsx", header=[f'SDG_11.6-{scenario}'])
    CO2_leverage['SDG'].to_excel(Out_folder / "SDG_14.3-NUT2.xlsx", header=[f'SDG_14.3-{scenario}'])
    RE_cap_built_NUTS['SDG'].to_excel(Out_folder / "SDG_11.3-NUT2.xlsx", header=[f'SDG_11.3-{scenario}'])

    # Europe-level summary exports.
for i in [
        'SDG_7_2_1', 'SDG_13_2_2', 'SDG_15_3_1',
        'SDG_6_4_2', 'SDG_8_5_2', 'SDG_8_1_1',
        'SDG_12_2_2', 'SDG_14_5_1', 'SDG_9_4_1',
        'SDG_7_b', 'SDG_10_2', 'SDG_10_4', 'SDG_17_3',
        'SDG_9_5', 'SDG_7_1', 'SDG_3_9', 'SDG_12_c',
        'SDG_11_6', 'SDG_14_3', 'SDG_11_3'
    ]:
        pd.DataFrame.from_dict(globals()[i]).to_excel(OUTPUT_DIR / f"{i}-Europ.xlsx")


print("------ DONE -------")
