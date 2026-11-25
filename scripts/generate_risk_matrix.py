# scripts/generate_risk_matrix.py
import os
import sys
import io
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Force UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Ensure directories
os.makedirs('data', exist_ok=True)
os.makedirs('figures', exist_ok=True)

def build_risk_matrix():
    print("=" * 70)
    print("BUILDING PRESSURE-PATHWAY-RECEPTOR RISK REGISTER (SECTION 4)")
    print("=" * 70)

    # 12 detailed industrial risk pathways for Erdemir BF-BOF Operations
    risk_data = [
        {
            'ID': 'R-01',
            'Activity': 'Cooling Water System',
            'Pressure': 'Thermal Discharge (elevated sea temp)',
            'Pathway': 'Surface outfall canal into Ereğli Bay',
            'Receptor': 'Subtidal Macroalgae (Cystoseira barbata) & Benthos',
            'Realm': 'Marine & Coastal',
            'Potential Consequence': 'Thermal stress, canopy regression, local benthic hypoxia',
            'L': 4, 'C': 4, 'S': 4,
            'Evidence': 'Level A/B (Modeled plume + known thermal sensitivity)',
            'Confidence': 'Medium-High'
        },
        {
            'ID': 'R-02',
            'Activity': 'Cooling Water System',
            'Pressure': 'Seawater Intake Entrainment / Impingement',
            'Pathway': 'Submerged cooling water intake screens',
            'Receptor': 'Pelagic Fish Larvae & Gelatinous Zooplankton (Aurelia/Rhizostoma)',
            'Realm': 'Marine & Coastal',
            'Potential Consequence': 'Mortality of early life stages, local food web depletion',
            'L': 4, 'C': 3, 'S': 3,
            'Evidence': 'Level B (Hydraulic intake volumes & regional fish spawning)',
            'Confidence': 'Medium'
        },
        {
            'ID': 'R-03',
            'Activity': 'Port Logistics & Shipping',
            'Pressure': 'Underwater Noise & Vessel Collision',
            'Pathway': 'Maneuvering ore/coal bulk carriers in harbor waters',
            'Receptor': 'Black Sea Cetaceans (Phocoena phocoena, Tursiops truncatus)',
            'Realm': 'Marine & Coastal',
            'Potential Consequence': 'Acoustic masking, displacement from coastal feeding corridors',
            'L': 3, 'C': 4, 'S': 5,
            'Evidence': 'Level B (Port call frequency & regional dolphin presence)',
            'Confidence': 'Medium'
        },
        {
            'ID': 'R-04',
            'Activity': 'Port Infrastructure & Berths',
            'Pressure': 'Physical Disturbance & Coastal Shading',
            'Pathway': 'Breakwaters, docks, cargo handling',
            'Receptor': 'European Shag (Gulosus aristotelis) & Seabirds',
            'Realm': 'Marine & Coastal',
            'Potential Consequence': 'Disturbance to cliff breeding roosts, shift to artificial perches',
            'L': 4, 'C': 2, 'S': 3,
            'Evidence': 'Level A (Recorded at 1.0 km on harbor breakwaters)',
            'Confidence': 'High'
        },
        {
            'ID': 'R-05',
            'Activity': 'Freshwater Extraction',
            'Pressure': 'Hydrological Flow Depletion',
            'Pathway': 'Kızılcapınar Dam abstraction for mill processes',
            'Receptor': 'Riparian Mammal (Lutra lutra) & Amphibians',
            'Realm': 'Freshwater & Riparian',
            'Potential Consequence': 'Reduced downstream ecological flow, pool desiccation, loss of holts',
            'L': 3, 'C': 4, 'S': 4,
            'Evidence': 'Level B (Water balance records & regional otter distribution)',
            'Confidence': 'Medium'
        },
        {
            'ID': 'R-06',
            'Activity': 'Plant Stormwater & Surface Runoff',
            'Pressure': 'Sedimentation & Trace Metal Runoff',
            'Pathway': 'Sheet flow into lower Gülüç River during storms',
            'Receptor': 'Riparian Keystone Flora (Platanus orientalis) & Macroinvertebrates',
            'Realm': 'Freshwater & Riparian',
            'Potential Consequence': 'Root zone heavy metal accumulation, benthic smothering',
            'L': 3, 'C': 3, 'S': 3,
            'Evidence': 'Level A/B (River confluence at 0.55 km & industrial drainage)',
            'Confidence': 'Medium'
        },
        {
            'ID': 'R-07',
            'Activity': 'Sintering & Blast Furnaces',
            'Pressure': 'Acidic Gas Deposition (SO2, NOx)',
            'Pathway': 'Atmospheric plume dispersion & wet/dry acid deposition',
            'Receptor': 'Climax Deciduous Forest (Fagus orientalis, Carpinus betulus)',
            'Realm': 'Terrestrial Forest & Hillslope',
            'Potential Consequence': 'Soil acidification, foliar nutrient leaching, reduced growth',
            'L': 3, 'C': 3, 'S': 3,
            'Evidence': 'Level B (Stack height dispersion & downwind forest hills)',
            'Confidence': 'Medium'
        },
        {
            'ID': 'R-08',
            'Activity': 'Sintering & Material Yards',
            'Pressure': 'Fugitive Dust & Heavy Metal Fallout',
            'Pathway': 'Windborne PM10/PM2.5 from coal/ore yards & coking ovens',
            'Receptor': 'Epilithic Lichens (Protoparmeliopsis) & Spring Flora (Galanthus plicatus)',
            'Realm': 'Terrestrial Forest & Hillslope',
            'Potential Consequence': 'Stomatal occlusion, reduced photosynthetic rate, lichen loss',
            'L': 4, 'C': 3, 'S': 4,
            'Evidence': 'Level A (Local ambient PM10 data & lichen at 1.0 km)',
            'Confidence': 'High'
        },
        {
            'ID': 'R-09',
            'Activity': 'Slag Handling & Storage Yards',
            'Pressure': 'Alkaline Dust & Soil Leaching',
            'Pathway': 'Unvegetated slag heaps subject to wind & rain erosion',
            'Receptor': 'Hillslope Scrub (Quercus ilex) & Soil Microfauna',
            'Realm': 'Terrestrial Forest & Hillslope',
            'Potential Consequence': 'Soil pH elevation, micro-habitat fragmentation, ruderal invasion',
            'L': 3, 'C': 2, 'S': 3,
            'Evidence': 'Level B (Slag yard coordinates & proximity to coastal scrub)',
            'Confidence': 'Medium'
        },
        {
            'ID': 'R-10',
            'Activity': 'Industrial Land Occupation',
            'Pressure': 'Habitat Loss & Physical Barrier Effect',
            'Pathway': 'Fenced 400-hectare perimeter & road corridors',
            'Receptor': 'Large Mammals (Capreolus capreolus, Sus scrofa)',
            'Realm': 'Terrestrial Forest & Hillslope',
            'Potential Consequence': 'Disruption of coastal-to-interior migratory pathways',
            'L': 5, 'C': 2, 'S': 2,
            'Evidence': 'Level A (Permanent physical perimeter infrastructure)',
            'Confidence': 'High'
        },
        {
            'ID': 'R-11',
            'Activity': '24/7 Mill & Port Operations',
            'Pressure': 'Artificial Light at Night (ALAN)',
            'Pathway': 'High-mast lighting across yards, berths, and stacks',
            'Receptor': 'Nocturnal Insects (Polyphylla fullo) & Migratory Birds',
            'Realm': 'Terrestrial Forest & Hillslope',
            'Potential Consequence': 'Phototactic exhaustion, disorientation along Black Sea flyway',
            'L': 4, 'C': 2, 'S': 3,
            'Evidence': 'Level A/B (Continuous nocturnal illumination & insect records)',
            'Confidence': 'Medium-High'
        },
        {
            'ID': 'R-12',
            'Activity': 'Marine Ballast Water Discharge',
            'Pressure': 'Introduction of Invasive Alien Species',
            'Pathway': 'Discharge from incoming international raw material bulk carriers',
            'Receptor': 'Native Bivalves (Mytilus) & Native Gastropods',
            'Realm': 'Marine & Coastal',
            'Potential Consequence': 'Proliferation of invasive predators (e.g. Rapana venosa)',
            'L': 3, 'C': 4, 'S': 4,
            'Evidence': 'Level B (Established Rapana records & international maritime trade)',
            'Confidence': 'Medium'
        }
    ]

    df_risk = pd.DataFrame(risk_data)
    
    # Calculate Risk Score R = L * C * S (1 to 125)
    df_risk['Risk_Score'] = df_risk['L'] * df_risk['C'] * df_risk['S']

    # Risk Classification
    def classify_risk(r):
        if r <= 20: return 'Low (1-20)'
        elif r <= 50: return 'Moderate (21-50)'
        elif r <= 80: return 'High (51-80)'
        else: return 'Very High (81-125)'

    df_risk['Risk_Category'] = df_risk['Risk_Score'].apply(classify_risk)
    df_risk = df_risk.sort_values(by='Risk_Score', ascending=False)

    df_risk.to_csv('data/risk_matrix.csv', index=False, encoding='utf-8')
    print("Saved 'data/risk_matrix.csv'")
    print("\nSummary of Risk Rankings:")
    for _, r in df_risk.iterrows():
        print(f"[{r['ID']}] {r['Risk_Score']:3d} ({r['Risk_Category']}) | {r['Pressure'][:30]} -> {r['Receptor'][:30]}")

    # 2. Generate publication-quality Risk Matrix Heatmap Plot
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)

    colors = {'High (51-80)': '#d9534f', 'Moderate (21-50)': '#f0ad4e', 'Low (1-20)': '#5cb85c'}
    
    # Scatter plot: Likelihood vs Consequence, bubble size proportional to Sensitivity
    for cat, grp in df_risk.groupby('Risk_Category'):
        ax.scatter(
            grp['C'] + np.random.uniform(-0.08, 0.08, len(grp)), 
            grp['L'] + np.random.uniform(-0.08, 0.08, len(grp)),
            s=grp['Risk_Score'] * 8,
            color=colors.get(cat, '#337ab7'),
            alpha=0.75,
            edgecolors='black',
            linewidth=1.2,
            label=f"{cat} (n={len(grp)})"
        )

    # Annotate risk IDs
    for _, row in df_risk.iterrows():
        ax.annotate(
            row['ID'], 
            (row['C'], row['L']),
            textcoords="offset points", 
            xytext=(0, 6), 
            ha='center', 
            fontsize=9, 
            fontweight='bold'
        )

    ax.set_title("Figure 4: Erdemir Biodiversity Pressure–Receptor Risk Screening Matrix\n($R = L \\times C \\times S$)", fontsize=13, fontweight='bold', pad=15)
    ax.set_xlabel("Ecological Consequence Severity (C: 1 = Minor, 5 = Critical)", fontsize=11, fontweight='bold')
    ax.set_ylabel("Likelihood / Exposure Frequency (L: 1 = Rare, 5 = Continuous)", fontsize=11, fontweight='bold')
    ax.set_xlim(1.5, 4.8)
    ax.set_ylim(1.8, 5.2)
    ax.set_xticks([2, 3, 4, 5])
    ax.set_yticks([2, 3, 4, 5])
    ax.legend(title="Risk Severity Tier (Bubble size ~ Risk Score)", frameon=True, loc='lower right')
    
    plt.tight_layout()
    fig.savefig('figures/fig4_risk_matrix.png', dpi=300)
    plt.close()
    print("Saved 'figures/fig4_risk_matrix.png'")

    # 3. Generate Bow-Tie Diagram for Top Risk: R-01 Thermal Discharge & R-08 Dust Deposition
    create_bowtie_diagram()

def create_bowtie_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.axis('off')

    # Title
    ax.text(0.5, 0.96, "Figure 5: Bow-Tie Risk Management Framework for Erdemir Primary Pressures\n(Mandatory Section 4 Risk Diagram)", 
            ha='center', va='top', fontsize=12, fontweight='bold')

    # Draw Central Event Box (Top Event)
    central_box = patches.FancyBboxPatch((0.41, 0.40), 0.18, 0.22, boxstyle="round,pad=0.03", 
                                          fc='#337ab7', ec='black', lw=1.5)
    ax.add_patch(central_box)
    ax.text(0.50, 0.51, "CENTRAL EVENT\n\nThermal Plume & Dust\nThreshold Exceedance\nin Receiving Receptors", 
            ha='center', va='center', color='white', fontweight='bold', fontsize=10)

    # Left Side: Threats & Preventive Barriers
    threats = [
        ("Once-through Seawater\nCooling Discharge (ΔT > 3°C)", 0.75),
        ("Uncovered Coal/Ore Storage\n& Sinter Flue Gas PM", 0.50),
        ("Industrial Stormwater\nRunoff into Gülüç River", 0.25)
    ]
    
    for t_text, y in threats:
        # Threat box
        t_box = patches.FancyBboxPatch((0.03, y - 0.07), 0.16, 0.13, boxstyle="round,pad=0.02", fc='#f8f9fa', ec='#d9534f', lw=1.5)
        ax.add_patch(t_box)
        ax.text(0.11, y, t_text, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#c9302c')

        # Preventive Barrier box
        b_box = patches.FancyBboxPatch((0.24, y - 0.05), 0.12, 0.10, boxstyle="round,pad=0.02", fc='#e8f4f8', ec='#337ab7', lw=1.2)
        ax.add_patch(b_box)
        
        # Connectors
        ax.annotate('', xy=(0.24, y), xytext=(0.19, y), arrowprops=dict(arrowstyle="->", lw=1.5, color='#333'))
        ax.annotate('', xy=(0.41, 0.51), xytext=(0.36, y), arrowprops=dict(arrowstyle="->", lw=1.5, color='#333'))

    ax.text(0.30, 0.75, "Continuous Outfall\nMonitoring & Multiport\nDiffusers", ha='center', va='center', fontsize=7.5)
    ax.text(0.30, 0.50, "Dust Suppression Mists,\nWindbreak Fences &\nESP Baghouses", ha='center', va='center', fontsize=7.5)
    ax.text(0.30, 0.25, "Oil Skimmers &\nSedimentation Basins\n(ISO 14001)", ha='center', va='center', fontsize=7.5)

    # Right Side: Mitigative Barriers & Consequences
    consequences = [
        ("Cystoseira Algal Die-Off\n& Benthic Depopulation", 0.75),
        ("Foliar Stomatal Clogging\n& Lichen Disappearance", 0.50),
        ("Gülüç Siltation &\nLutra lutra Habitat Loss", 0.25)
    ]

    for c_text, y in consequences:
        # Mitigative Barrier box
        mb_box = patches.FancyBboxPatch((0.64, y - 0.05), 0.12, 0.10, boxstyle="round,pad=0.02", fc='#fcf8e3', ec='#f0ad4e', lw=1.2)
        ax.add_patch(mb_box)

        # Consequence box
        c_box = patches.FancyBboxPatch((0.81, y - 0.07), 0.16, 0.13, boxstyle="round,pad=0.02", fc='#f8f9fa', ec='#d9534f', lw=1.5)
        ax.add_patch(c_box)
        ax.text(0.89, y, c_text, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#c9302c')

        # Connectors
        ax.annotate('', xy=(0.64, y), xytext=(0.59, 0.51), arrowprops=dict(arrowstyle="->", lw=1.5, color='#333'))
        ax.annotate('', xy=(0.81, y), xytext=(0.76, y), arrowprops=dict(arrowstyle="->", lw=1.5, color='#333'))

    ax.text(0.70, 0.75, "Artificial Reef Substrates\n& Thermal Plume\nDeflection Groins", ha='center', va='center', fontsize=7.5)
    ax.text(0.70, 0.50, "Phytoremediation Green\nBuffer Strips\n(Alnus & Carpinus)", ha='center', va='center', fontsize=7.5)
    ax.text(0.70, 0.25, "Constructed Wetland\nBio-swales &\nRiparian Restorations", ha='center', va='center', fontsize=7.5)

    # Labels for headers
    ax.text(0.11, 0.88, "PRIMARY THREATS", ha='center', va='center', fontweight='bold', fontsize=10, color='#333')
    ax.text(0.30, 0.88, "PREVENTIVE BARRIERS", ha='center', va='center', fontweight='bold', fontsize=10, color='#337ab7')
    ax.text(0.70, 0.88, "MITIGATIVE BARRIERS (NbS)", ha='center', va='center', fontweight='bold', fontsize=10, color='#f0ad4e')
    ax.text(0.89, 0.88, "ECOLOGICAL IMPACTS", ha='center', va='center', fontweight='bold', fontsize=10, color='#d9534f')

    plt.tight_layout()
    fig.savefig('figures/fig5_bowtie_diagram.png', dpi=300)
    plt.close()
    print("Saved 'figures/fig5_bowtie_diagram.png'")

if __name__ == '__main__':
    build_risk_matrix()
