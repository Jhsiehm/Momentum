"""Descriptive bill taxonomy for the pinned 115th–118th Congress inventory.

Only the introduced official title, official policy, subjects and initial referral
codes are classification inputs. No training, temporal claims or outcome features.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree as ET
from zipfile import ZipFile

VERSION = "stage-taxonomy-v1"
PROJECTION = Path("data/stage-study/projection3")
BULK = Path("data/stage-bulk")
OUT = Path("data/backtest-20261218/taxonomy")
INDEX_HASH = "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda"
MANIFEST_HASH = "8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce"
FIELDS = ("id", "policy", "bill_type", "industry", "sector", "topics", "referrals", "basis")
SEP = " | "
UNKNOWN = "Unknown"
OTHER = "Other / unclear mechanism"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalized(text):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKC", text).casefold()).split())


def pattern(words):
    return re.compile(r"\b(?:" + words + r")\b")


# First match wins. Narrow named actions precede generic program and amendment language.
TYPES = [
    ("postal", "Post office designation",
     r"(?:re)?designate|rename|name the (?:facility|post office)"),
    ("asset", "Other facility or place naming",
     r"(?:re)?designate (?:the |a )?(?:[a-z0-9]+ ){0,12}(?:building|courthouse|facility|station|hospital|clinic|medical center|bridge|street|highway|road|airport|visitor center|mountain|peak|park) .{1,180} as|rename the (?:[a-z0-9]+ ){0,10}(?:building|courthouse|facility|station|hospital|clinic|medical center|bridge|airport|park|road)"),
    ("medal", "Medals, memorials and honors",
     r"(?:gold|honorary|commemorative) medals?|medal of honor|commemorative (?:coins?|stamps?|works?)|mint coins|congressional award|honorary citizen|commemorate|memorial to|memorial in honor|national memorial"),
    ("relief", "Private relief", r"^(?:a bill )?for the relief of|^(?:a bill )?to provide (?:for )?the relief of"),
    ("land", "Land or property transfer",
     r"(?:convey|transfer|exchange|conveyance|sale|acquisition) (?:of |to )?.{0,75}(?:lands?|parcels?|tracts?|real property|federal property|acreage)|(?:lands?|property) (?:transfer|exchange|conveyance)|take .{1,70} into trust"),
    ("territory", "Conservation or heritage designation",
     r"(?:designate|establish|expand|modify the boundaries of) .{0,120}(?:wilderness|national (?:parks?|monuments?|forests?|preserves?|trails?|recreation areas?|heritage areas?)|wild and scenic rivers?|wildlife refuges?|conservation areas?)"),
    ("recognition", "Recognition or charter",
     r"(?:federal |extend |provide |grant )(?:recognition|recognize) .{0,90}(?:tribe|nation|band|indians)|recognize .{0,90} as (?:an? )?(?:indian|federally recognized) tribe|(?:grant|provide|amend) (?:a |the )?(?:federal |congressional )?charter|charter the"),
    ("appropriation", "Appropriations and rescissions",
     r"^(?:a bill )?(?:making|to make|to provide|providing) (?:[a-z0-9]+ ){0,7}appropriations|(?:rescission of|rescind) (?:[a-z0-9]+ ){0,6}(?:funds|appropriations|balances|budget authority)|making continuing appropriations"),
    ("sanctions", "Sanctions and trade restrictions",
     r"(?:impose|enforce|lift|remove|terminate|repeal|provide for|authorize|expand|strengthen|with respect to) .{0,55}sanctions|trade embargo|(?:ban|prohibit|restrict) (?:the )?(?:importation|exportation|imports?|exports?)"),
    ("tariff", "Tariff or customs treatment", r"tariff|customs dut(?:y|ies)|(?:suspend|reduce|extend) .{0,50}dut(?:y|ies) on"),
    ("taxrelief", "Tax credits, deductions and exclusions",
     r"(?:income |payroll |excise |refundable |federal )?tax credits?|(?:credit|deduction|exclusion|exemption) (?:against|from|for|with respect to) .{0,40}(?:tax|income)|(?:internal revenue code|income tax|gross income) .{0,140}(?:credit|deduct(?:ibility|ion|ions)?|exclu(?:de|sion)|exempt(?:ion)?|tax free)|exclu(?:de|sion) .{0,90}(?:from gross income|from income tax)"),
    ("tax", "Other tax or revenue change",
     r"internal revenue code|(?:impose|repeal|increase|reduce|extend|modify) (?:[a-z0-9]+ ){0,9}(?:tax|taxes|taxation)|tax (?:rate|treatment|liability|relief|benefits?|incentives?)"),
    ("reauth", "Reauthorization or extension",
     r"reauthoriz(?:e|ation)|extend (?:the )?(?:authorization|authority|duration|deadline|period|date|time|termination|expiration|sunset|applicability|effectiveness|availability|program)|extend .{0,60}(?:through fiscal year|for (?:one|two|three|four|five|[0-9]+) years?)"),
    ("funding", "Funding authorization or restriction",
     r"authoriz(?:e|ation of) (?:[a-z]+ ){0,3}appropriations|(?:prohibit|restrict|limit|prevent|bar|withhold|deny) .{0,60}(?:funding|funds|federal financial assistance|expenditure)|(?:increase|provide|reduce|eliminate|restore|establish|allocate) (?:[a-z]+ ){0,5}(?:funding|funds)|establish .{0,60}trust fund"),
    ("grant", "Grants and competitive awards",
     r"(?:grant|grants) (?:programs?|to (?:states|local|tribal|eligible|institutions|organizations|support|assist|carry|improve|provide|help|address|increase|expand|prevent|reduce|promote|establish|develop|fund)|for)|(?:award|provide|make|administer|issue|establish) (?:[a-z]+ ){0,5}grants|grant making|financial assistance to states"),
    ("credit", "Loans, guarantees or debt relief", r"loans?|loan guarantees?|credit assistance|debt (?:relief|cancellation|forgiveness)|forgive .{0,40}debt"),
    ("commission", "Commission, board or task force",
     r"(?:establish|create|authorize|convene|form) .{0,100}(?:task force|working group|advisory (?:panel|committee|group)|council|commission|review board)"),
    ("study", "Study, audit or report",
     r"(?:conduct|carry out|submit|prepare|provide|produce|publish|issue|commission|perform|require|undertake|direct|complete) .{0,110}(?:stud(?:y|ies)|reports?|review|audit|assessment|evaluation|survey|investigation)|(?:require|direct) .{0,80}to (?:study|analyze|evaluate|review|investigate|audit|report|assess)|(?:feasibility|special resource) study|report to congress"),
    ("penalties", "Penalties, offenses or civil liability",
     r"(?:criminal|civil) (?:penalt(?:y|ies)|offenses?|liability|actions?|cause of action)|punish|punishable|sentencing|mandatory minimum|criminalize|make it (?:a (?:crime|felony)|unlawful)|increase (?:the )?penalties|right of action"),
    ("repeal", "Repeal, rescission or termination",
     r"repeal|rescind|abolish|eliminate the (?:department|office|agency|program)|terminate the (?:program|authority|requirement|declaration)|withdraw from"),
    ("ban", "Prohibition or restriction",
     r"prohibit|prohibition|moratorium|ban the|prevent the use|restrict (?:the |access|use)|bar the|make unlawful|limitation on|limit the (?:use|authority|ability)"),
    ("eligibility", "Eligibility, benefits or coverage",
     r"eligib(?:le|ility)|entitlement to|benefits for|(?:extend|improve|expand|increase|provide|ensure|restore|require|enhance) .{0,75}(?:benefits|coverage|access to care|access to health care|compensation|pensions?|reimbursement|payments? to)|coverage of|covered under"),
    ("waiver", "Exception, exemption or waiver",
     r"exempt|exemption|waivers?|waive|provide (?:an? )?exception|exclude .{0,75} from"),
    ("pilot", "Pilot or demonstration", r"pilot (?:program|project)|demonstration (?:program|project)"),
    ("disclosure", "Disclosure, transparency or notice",
     r"disclos(?:e|ure)|transparency|publicly available|(?:issue|provide|require|give) .{0,60}(?:notification|notice)|reporting requirements?|notify congress"),
    ("program", "New program, institution or plan",
     r"(?:establish|create|develop|launch|implement|carry out) .{0,100}(?:program|fund|initiative|office|center|agency|department|strategy|plan|framework|system|network|registry|database|corps|institute|administration)"),
    ("require", "Mandate or standard",
     r"require|mandate|establish .{0,80}(?:standards?|requirements?|criteria|guidelines?|regulations?)|direct the|ensure that"),
    ("permit", "Permission or authorization",
     r"authorize|permit|allow|give .{0,50}authority|provide authority|empower"),
    ("amend", "Other statutory amendment", r"amend|modify|revise|clarify|update|reform|codify|change the"),
]
TYPE_RULES = tuple((key, label, pattern(words)) for key, label, words in TYPES)
POSTAL = pattern(r"(?:united states )?postal service|post office|postal facility|postal building")


def mechanism(title):
    if not title:
        return "missing", UNKNOWN
    for key, label, rule in TYPE_RULES:
        if key == "postal" and not (POSTAL.search(title) and " as " in title):
            continue
        if rule.search(title):
            return key, label
    return "other", OTHER


# Domain-specific expressions match complete words after normalization. The official
# policy label selects a domain, never the first or most common subject in a bill.
DOMAINS = {}


def domain(name, policies, **sectors):
    table = [(key.replace("_", " "), pattern(terms)) for key, terms in sectors.items()]
    for policy in policies:
        require(policy not in DOMAINS, "Duplicate policy")
        DOMAINS[policy] = (name, table)


domain("Health care", ["Health"],
       Medicare="medicare|title xviii",
       Medicaid_and_CHIP="medicaid|chip|children s health insurance|title xix",
       Drugs_and_devices="drugs?|pharmaceuticals?|medications?|medical devices?|pharmacy|pharmacists?|prescription|insulin|biologics?",
       Mental_health_and_addiction="mental health|behavioral health|suicide|substance (?:use|abuse)|addiction|opioids?",
       Maternal_and_child_health="maternal|maternity|pregnancy|pregnant|prenatal|infant|childbirth|pediatric|child health|reproductive|abortion|contraception",
       Epidemics_and_immunization="pandemic|covid 19|coronavirus|vaccin(?:e|es|ation)|infectious|immunization|communicable|epidemic",
       Hospitals_and_clinics="hospitals?|clinics?|community health centers?|health facilities|rural health|emergency medical services",
       Health_workforce="nurses?|nursing workforce|physicians?|doctors?|health (?:personnel|professions?|workforce)|medical education",
       Insurance_and_affordability="health insurance|health care costs|health coverage|health care coverage|health plan|affordable care act|patient protection|insurance coverage|surprise billing",
       Long_term_care="long term (?:care|services)|nursing (?:homes?|facilities)|home health|hospice",
       Medical_research_and_disease="cancer|disease|disorders?|medical research|national institutes? of health|diabetes|alzheimer|clinical trials?|rare diseases?")
domain("Defense and veterans", ["Armed Forces and National Security"],
       Veterans_health="veterans? (?:medical|health)|veterans? affairs .{0,80}(?:medical|health|hospital|mental|physician|care|clinic)|va medical|veterans?.{0,40}health care",
       Veterans_education_and_jobs="veterans? (?:education|employment|training)|veterans?.{0,50}educational assistance|gi bill|veteran owned",
       Veterans_benefits_and_services="veterans? affairs|veterans? (?:pensions?|benefits?|disability|compensation|homelessness|cemeteries)|veteran families|service connected|title 38|disabled veterans?",
       Service_members_and_families="military (?:personnel|families|spouses?|dependents?|retirement)|members? of (?:the )?(?:armed forces|uniformed services)|servicemembers?|tricare|military pay|national guard|reserve components?",
       Defense_programs_and_acquisition="defense (?:budget|authorization|appropriations|acquisition|contract|production)|military (?:construction|procurement|equipment)|weapons systems?|naval vessels?|defense industry|bases and installations",
       Intelligence_and_cybersecurity="intelligence|cybersecurity|cyber security|surveillance|classified information|espionage",
       Weapons_and_military_operations="military operations|war powers|nuclear weapons?|missiles?|hostilities|use of (?:military|armed) force|arms control|military assistance")
domain("Public administration", ["Government Operations and Politics", "Congress"],
       Postal_services="postal|post offices?|mail delivery|mail service|mailing",
       Elections_and_campaigns="elections?|voting|campaigns?|ballots?|redistricting|voters?|electoral|political advertising",
       Public_workforce="federal employees?|government employees?|civil service|federal workforce|employee pay|federal retirement|personnel management|public employees?|government personnel|government employee",
       Public_buildings_and_property="federal (?:building|property|facilities)|government buildings|courthouse|general services administration|public buildings",
       Congress_and_legislative_procedure="members? of congress|congressional (?:operations|officers|employees|committees|pay|salaries)|congressional districts|legislative rules|capitol|library of congress|congressional budget office|legislative branch|house of representatives|senators?",
       Ethics_and_transparency="ethics|conflicts? of interest|financial disclosure|lobbying|public corruption|whistleblowers?|freedom of information|public records|government information and archives",
       Public_procurement="federal contracts?|contractors?|procurement|government contracts?|public contracts",
       Executive_agencies_and_oversight="executive (?:agency|orders?|branch)|federal agencies|regulatory (?:reform|procedures|agencies)|inspectors? general|presidential powers|administrative law|rulemaking|government accountability",
       State_local_and_territorial="state and local|local governments?|territories|district of columbia|puerto rico|census|territorial status")
domain("Tax and public finance", ["Taxation", "Economics and Public Finance"],
       Business_and_investment_taxes="business (?:income|investment|expenses)|capital gains|corporate|depreciation|business tax|business income|business credits?|capital assets|qualified opportunity|small business",
       Individual_and_family_taxes="child tax|dependent care|earned income|individual income|standard deduction|personal exemption|individuals?|married|families|child and dependent|state and local taxes",
       Retirement_and_savings_taxes="retirement|pension|savings accounts?|employee benefits|401 k|individual retirement|social security benefits",
       Energy_and_environmental_taxes="energy|electric vehicles?|emissions|carbon|biodiesel|solar|renewable|fuel|clean electricity",
       Excise_and_sales_taxes="excise|sales tax|alcohol|tobacco|cigarettes?|tax on (?:beer|wine|gasoline)",
       Estates_and_gifts="estate tax|estate and gift|inheritance|gift taxes?|decedents?",
       Tax_administration="internal revenue service|tax administration|taxpayers?|tax returns?|tax collection|tax compliance|tax enforcement",
       Budget_and_debt="budget (?:process|deficits?|control|enforcement|authority)|debt (?:limit|ceiling)|national debt|public debt|balanced budget|spending limits?",
       Government_spending="appropriations|rescissions?|federal spending|agency funding|government shutdown|fiscal year",
       Credits_and_deductions="income tax credits?|income tax deductions?|income tax exclusion|tax credits?|tax deduction")
domain("Justice and public safety", ["Crime and Law Enforcement", "Law"],
       Firearms_and_explosives="firearms?|gun|guns|weapons?|ammunition|explosives|background checks",
       Controlled_substances="controlled substances?|marijuana|cannabis|opioids?|drug trafficking|fentanyl|narcotics?",
       Victim_protection_and_abuse="trafficking in persons|human trafficking|sexual|domestic violence|victims?|child abuse|child exploitation|violence against women|missing children",
       Policing_and_investigation="police|law enforcement (?:officers?|agencies|administration|training)|criminal investigation|federal bureau of investigation|body cameras?|policing",
       Courts_and_judges="judges?|judicial|district courts?|supreme court|circuit courts?|courts? of appeals|judgeships?|jurisdiction and venue|court of federal claims",
       Criminal_procedure_and_corrections="criminal procedure|sentenc(?:e|es|ing)|prisons?|incarcerat(?:ed|ion)|correctional|prisoners?|juvenile justice|bail|probation|inmates?|criminal justice|death penalty",
       Civil_litigation="civil (?:actions?|liability|procedure|rights of action)|class actions?|lawsuits?|tort|arbitration|damages|attorney fees|government liability",
       Fraud_and_digital_crime="fraud|money laundering|identity theft|cybercrime|electronic surveillance|computer crime|ransomware")
domain("Foreign affairs and trade", ["International Affairs", "Foreign Trade and International Finance"],
       Sanctions_and_export_controls="sanctions|embargo|export (?:controls?|restrictions?)|trade restrictions|prohibit (?:the )?(?:importation|exportation)",
       Customs_and_market_access="tariffs?|customs|duties|duty on|trade (?:agreements?|negotiations|barriers|promotion|deficits?)|free trade|international trade",
       Foreign_aid_and_relief="foreign (?:aid|assistance)|humanitarian|international (?:relief|development)|development assistance|global health|refugees?|food aid",
       Defense_and_security_cooperation="military (?:assistance|sales|aid|cooperation)|arms (?:sales|transfers|control)|defense (?:cooperation|articles|assistance)|security assistance|nato|nuclear (?:weapons|proliferation)|terrorism",
       Human_rights_and_democracy="human rights|religious freedom|democracy|democratic institutions|freedom of expression|forced labor|political prisoners",
       Diplomacy_and_international_organizations="diplomacy|diplomatic|foreign service|embass(?:y|ies)|ambassadors?|united nations|international organizations|international cooperation|department of state|secretary of state",
       International_investment="foreign (?:direct )?investments?|international finance|development banks?|international monetary fund|world bank|investment in the united states")
domain("Education and training", ["Education"],
       Student_finance="student (?:loans?|aid|debt|financial)|pell grants?|tuition|college costs|loan forgiveness|educational assistance",
       Higher_education="higher education|postsecondary|colleges?|universit(?:y|ies)|graduate education|campuses?",
       Schools_and_instruction="elementary|secondary education|elementary and secondary|school districts?|public schools?|school (?:safety|administration|choice)|teachers?|curricul(?:um|a)|k 12|charter schools?",
       Early_childhood="early childhood|head start|preschool|kindergarten|pre kindergarten",
       Career_and_adult_education="career and technical|vocational|adult education|apprenticeships?|workforce|job training",
       Special_education="special education|individuals with disabilities education|students with disabilities|children with disabilities")
domain("Land, water and wildlife", ["Public Lands and Natural Resources", "Animals", "Water Resources Development"],
       Parks_heritage_and_trails="parks?|national (?:monument|recreation area|heritage area|historic)|historic sites?|trails?|cultural resources|historic preservation|memorials?|recreation areas",
       Forests_and_fire="forest|forests|forestry|timber|wildfires?|wildland fire|forest service|trees",
       Land_management_and_transfers="federal land|public lands?|land (?:exchanges?|transfers?|management|conveyance)|convey|conveyance|parcels?|bureau of land management",
       Conservation_and_habitat="conservation|wilderness|wildlife|endangered|threatened species|habitats?|wild and scenic|refuges?|biodiversity",
       Fisheries_and_coasts="fish(?:eries|ery|ing)?|coastal|marine|oceans?|aquaculture|coral reefs?|aquatic",
       Animal_welfare_and_veterinary_care="animal (?:welfare|protection|diseases|testing)|dogs?|cats?|pets?|horses?|veterinar(?:y|ians?)|cruelty to animals|animal experiments?",
       Water_and_flood_management="water (?:supply|resources?|storage|use|projects?|infrastructure|conservation)|dams?|irrigation|canals?|floods?|flooding|levees?|waterways?|watersheds?|reclamation|drought|reservoirs?|water rights",
       Mining_and_minerals="mining|minerals?|mines?|hardrock|coal")
domain("Financial services", ["Finance and Financial Sector"],
       Banking_and_deposits="banking|banks?|depository|deposits?|deposit insurance|credit unions?|community bank|financial institutions|bank holding",
       Securities_and_investment="securities|stocks?|investment (?:companies|advisers?|funds?|management)|capital markets|investors?|mutual funds?|derivatives|hedge funds?|public offerings?|stock exchange",
       Consumer_credit_and_finance="consumer (?:credit|financial|finance)|debt collection|credit (?:scores?|reports?|cards?|reporting)|payday|consumer lending|consumer protection",
       Mortgages_and_real_estate="mortgages?|housing finance|home loans?|homeowners?|real estate|foreclosure",
       Insurance="insurance|insurers?|reinsurance",
       Payments_and_digital_assets="digital (?:assets?|currenc(?:y|ies))|cryptocurrenc(?:y|ies)|virtual currency|stablecoins?|payments? (?:systems?|services?)|payment cards?|money transfers?",
       Financial_crime="money laundering|financial crimes?|illicit finance|fraud|beneficial ownership|bank secrecy act",
       Monetary_policy="federal reserve|monetary policy|central bank|coinage|coins?|currency")
domain("Transportation and infrastructure", ["Transportation and Public Works"],
       Aviation="aviation|airports?|aircraft|airlines?|air carriers?|pilots?|air traffic|air transportation|aeronautics|unmanned aircraft",
       Rail_and_transit="rail(?:roads?|ways?|road|way)?|amtrak|trains?|public (?:transit|transportation)|mass transit|transit systems?|buses|bus service",
       Roads_and_bridges="roads?|highways?|bridges?|surface transportation|interstate system|bicycles?|pedestrian|roadways?",
       Vehicles_and_trucking="trucking|trucks?|motor (?:carriers?|vehicles?)|automobiles?|drivers?|vehicle safety|commercial motor|automotive",
       Maritime_and_ports="maritime|ships?|ports?|harbors?|vessels?|coast guard|navigation|inland waterways?|shipping",
       Water_and_public_works="water (?:supply|infrastructure|projects?|resources)|wastewater|drinking water|public works|sewage|corps of engineers",
       Infrastructure_finance="infrastructure (?:bank|funding|investment)|transportation (?:funds?|financing|funding|programs funding)|highway trust fund")
domain("Business and consumer markets", ["Commerce"],
       Small_business_and_entrepreneurship="small businesses|small business|entrepreneurs?|entrepreneurship|startups?|business development|microenterprises?",
       Consumer_protection_and_safety="consumers?|consumer product safety|unfair or deceptive|product safety|deceptive practices|fraud|advertising",
       Manufacturing_and_supply_chains="manufactur(?:e|ing|ers?)|supply chains?|industrial (?:base|policy)|critical (?:materials?|supplies)|semiconductors?|domestic production",
       Online_services_and_privacy="internet|online|web applications|social media|digital platforms?|data (?:security|protection|privacy)|personal information|privacy|electronic commerce",
       Competition_and_corporate_governance="competition|antitrust|mergers?|monopol(?:y|ies)|corporate (?:governance|disclosure|responsibility)|corporations?|shareholders?",
       Travel_and_hospitality="travel|tourism|restaurants?|hotels?|hospitality|tourists?",
       Patents_and_creative_rights="patents?|trademarks?|copyright|intellectual property")
domain("Migration and borders", ["Immigration"],
       Refugees_and_asylum="refugees?|asylum|displaced persons|humanitarian parole|temporary protected status",
       Citizenship_and_residency="citizenship|naturalization|permanent (?:residence|resident|residency)|lawful status|deferred action|dreamers?|daca|adjustment of status",
       Visas_and_labor_migration="visas?|passports?|foreign (?:workers?|labor)|nonimmigrant|employment based|guest workers?|work permits?|immigrant workers?",
       Borders_and_enforcement="border|borders|unlawful immigration|illegal entry|unlawful entry|immigration enforcement|deportation|detention|removal|inadmissible|customs and border protection",
       Family_migration="family (?:reunification|relationships|sponsored)|unaccompanied|immigrant children|family separation")
domain("Technology and communications", ["Science, Technology, Communications"],
       Broadband_and_telecommunications="broadband|telecommunications|wireless|telephone|spectrum|internet access|communications act|federal communications commission|robocalls?|cellular|5g",
       Online_services_and_media="internet|social media|online|digital platforms?|broadcasting|television|radio|video services|web applications",
       Cybersecurity_and_privacy="cybersecurity|cyber security|computer security|identity theft|data (?:privacy|security|protection|breach)|personal information|privacy|cyber attacks?",
       Computing_and_innovation="computers?|computing|artificial intelligence|machine learning|quantum|semiconductors?|chips|information technology|advanced manufacturing",
       Space_and_aeronautics="space (?:administration|exploration|flight|science|launch)|outer space|nasa|satellites?|aeronautics|national aeronautics",
       Science_and_research="scientific|research (?:administration|grants?|funding|programs?)|research and development|national science foundation|science education|stem education|national laboratories")
domain("Agriculture and food", ["Agriculture and Food"],
       Nutrition_and_assistance="nutrition|food assistance|supplemental nutrition assistance|snap|food stamps?|school (?:meals?|lunch|breakfast)|food banks?|hunger|wic",
       Food_safety_and_labeling="food (?:safety|supply|labeling|products?)|food drug and cosmetic act|inspection of (?:meat|poultry)|foodborne|food labeling",
       Farm_finance_and_insurance="crop insurance|agricultural (?:prices|credit|loans?|subsidies)|farm (?:loans?|credit|programs?|bill)|commodity credit corporation|commodity programs?",
       Farming_and_livestock="livestock|cattle|dairy|poultry|milk|crops?|producers?|ranchers?|farmers?|farming|agricultural production|hemp|organic agriculture",
       Rural_development="rural (?:development|communities|areas|conditions|broadband|housing)|rural utilities",
       Agricultural_conservation="conservation|soil|agricultural (?:conservation|pollution)|farmland|watersheds?")
domain("Labor and employment", ["Labor and Employment"],
       Wages_and_hours="minimum wage|wages?|overtime|fair labor standards|equal pay|hours of work|compensation|earnings",
       Benefits_and_leave="paid (?:leave|sick)|family and medical leave|sick days?|parental leave|pensions?|retirement|employee benefits|unemployment (?:insurance|benefits|compensation)|unemployment",
       Workforce_and_apprenticeships="workforce|job training|employment and training|apprenticeships?|skills training|vocational|job creation",
       Unions_and_collective_bargaining="unions?|collective bargaining|labor management|national labor relations|organized labor|labor organizations",
       Worker_rights_and_safety="workplace|occupational safety|employee rights|employment discrimination|worker protection|worker safety|workers compensation|harassment|discrimination|child labor")
domain("Energy and utilities", ["Energy"],
       Oil_gas_and_pipelines="crude|oil|gas|petroleum|pipelines?|drilling|natural gas|liquefied natural gas|offshore leasing|gasoline",
       Renewable_energy_and_fuels="renewable|solar|wind|biofuels?|biomass|bioenergy|hydropower|hydroelectric|biodiesel|hydrogen|ethanol|geothermal",
       Nuclear_energy="nuclear|uranium|reactors?|atomic energy|radioactive waste",
       Electricity_and_storage="electricity|electric (?:power|grid|utilities|generation|transmission)|electrical grid|power (?:plants?|generation|grid|transmission)|energy storage|batteries|battery",
       Efficiency_and_clean_technology="energy (?:efficiency|conservation|savings)|energy efficient|clean energy|weatherization|carbon capture|energy research|emissions|electric vehicles?",
       Coal_and_mining="coal|mining|minerals?|mine lands?")
domain("Environmental services", ["Environmental Protection"],
       Climate_and_air_quality="climate|greenhouse gases|air (?:quality|pollution)|clean air|carbon (?:dioxide|emissions)|emissions|global warming|ozone",
       Drinking_water_and_pollution="water (?:quality|pollution|contamination|infrastructure)|drinking water|clean water|wastewater|water pollution control|sewer|waters of the united states",
       Waste_and_hazardous_materials="hazardous|toxic|waste|recycling|pfas|chemical|plastics?|pollutants?|superfund|pesticides|contaminants?",
       Environmental_review_and_permits="environmental (?:assessment|review|regulatory|impact|justice)|national environmental policy act|permits?|permitting|environmental protection agency",
       Ecosystems_and_coasts="ecosystems?|coastal|marine|oceans?|wildlife|restoration|conservation|wetlands?|lakes?|rivers?")
domain("Housing and community development", ["Housing and Community Development"],
       Housing_affordability_and_supply="low income|affordable housing|housing (?:supply|affordability|assistance)|public housing|housing choice|rental assistance|section 8|housing vouchers?|low and moderate",
       Homeownership_and_mortgages="home ?ownership|homeowners?|mortgages?|housing finance|home loans?|foreclosure|homebuyers?",
       Homelessness_and_shelter="homeless|homelessness|emergency shelter|supportive housing",
       Rental_housing_and_tenants="renters?|landlords?|tenants?|eviction|rentals?|rent",
       Community_development="community development|neighborhoods?|economic development|revitalization|community facilities")
domain("Tribal affairs", ["Native Americans"],
       Tribal_land_and_water="indian lands?|trust lands?|lands? (?:into|in) trust|land transfers?|water (?:rights|use|supply)|tribal lands?|reservations?",
       Tribal_health_and_services="indian health|health care|tribal (?:schools?|colleges?|education)|native education|minority health|social and development programs",
       Tribal_governance_and_recognition="recognition|federal indian relations|tribal (?:sovereignty|government|self governance|jurisdiction)|tribe of indians|indian claims|compact",
       Alaska_and_Hawaii="alaska natives?|native hawaiians?|native hawaiian|alaska native corporations")
domain("Emergency management", ["Emergency Management"],
       Disaster_recovery_and_insurance="disaster (?:relief|assistance|recovery|insurance|declaration)|emergency assistance|stafford|disaster areas?|flood insurance|disaster mitigation|federal emergency management agency",
       Natural_hazards="hurricanes?|tornadoes?|wildfires?|floods?|storms?|natural disasters?|earthquakes?|drought",
       Emergency_preparedness="emergency (?:planning|management|preparedness|response)|first responders?|emergency services|evacuation|firefighters?|preparedness",
       Homeland_security="homeland security|terrorism|counterterrorism|critical infrastructure")
domain("Social and family services", ["Social Welfare", "Families"],
       Retirement_and_disability="social security|supplemental security income|disability|disabled|elderly|aging|older (?:adults|americans)|retirement benefits",
       Children_and_foster_care="child welfare|child safety|children|adoption|foster care|child (?:care|support|protection)|childcare|child development|family services",
       Family_safety="domestic violence|domestic abuse|child abuse|family violence|victims?",
       Income_and_welfare_assistance="temporary assistance|needy families|poverty|welfare|cash assistance|income support|low income|community services block grant")
domain("Civil rights and liberties", ["Civil Rights and Liberties, Minority Issues"],
       Racial_and_ethnic_equality="racial|race|ethnic|african americans?|minorities|minority|civil rights act",
       Gender_and_sex_equality="sex|gender|sexual orientation|lgbt|women|girls",
       Religious_liberty="religion|religious|faith",
       Disability_rights="disabilities|disability|accessibility|disabled",
       Voting_and_democratic_rights="voting|elections?|voter|free speech|first amendment")
domain("Arts, history and sports", ["Arts, Culture, Religion", "Social Sciences and History", "Sports and Recreation"],
       Museums_and_heritage="museums?|smithsonian|cultural (?:centers|resources|heritage)|historical|historic|history|archaeology|memorials?",
       Arts_and_media="performing arts|arts|artists|music|musicians?|film|humanities|theater|copyright|authors?",
       Athletics_and_recreation="sports?|athletes?|athletics?|olympic|olympics|paralympic|recreation|baseball|football|basketball")
domain("Private legislation", ["Private Legislation"],
       Individual_relief="for the relief of|private legislation")


def classify(title, policy, topics=(), referrals=(), reserved=False):
    """A unique title-supported sector outranks subject-only evidence. Leave ties mixed."""
    policy = policy or UNKNOWN
    title_conflict = title is None
    title = normalized(title or "")
    topic_set = set(filter(None, topics))
    referral_set = set(filter(None, referrals))
    if reserved:
        key, bill_type = "reserved", UNKNOWN
    elif title_conflict:
        key, bill_type = "conflicting-titles", UNKNOWN
    else:
        key, bill_type = mechanism(title)
    industry, sector, rule = UNKNOWN, UNKNOWN, "unmapped"
    if key == "postal":
        industry, sector, rule = "Public administration", "Postal services", "postal"
    elif not reserved and policy in DOMAINS:
        industry, rules = DOMAINS[policy]
        terms = {normalized(t) for t in topic_set}
        scores = {label: (int(bool(rx.search(title))), sum(bool(rx.search(t)) for t in terms))
                  for label, rx in rules}
        best = max(scores.values())
        leaders = sorted(name for name, score in scores.items() if score == best)
        if best == (0, 0):
            sector, rule = industry + " — general", "policy-only"
        else:
            rule = ("title+" if best[0] else "") + "subjects=" + str(best[1])
            if len(leaders) == 1:
                sector = leaders[0]
            else:
                sector, rule = industry + " — mixed", rule + "+tie"
    elif reserved:
        rule = "reserved"
    return dict(policy=policy, bill_type=bill_type, industry=industry, sector=sector,
                topics=SEP.join(sorted(topic_set)) or UNKNOWN, referrals=SEP.join(sorted(referral_set)) or UNKNOWN,
                basis=f"type={key}, domain={'postal' if key == 'postal' else 'policy' if industry != UNKNOWN else 'unknown'}, sector={rule}")


def checked(path, expected):
    payload = path.read_bytes()
    require(sha256(payload).hexdigest() == expected, f"Changed input {path}")
    return payload


def introduced(raw, row):
    require(sha256(raw).hexdigest() == row["sha256"], f"Changed XML {row['id']}")
    require(b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw, "Unexpected XML declaration")
    bill = ET.fromstring(raw).find("bill")
    require(bill is not None, f"Missing bill {row['id']}")
    kind = (bill.findtext("type") or bill.findtext("billType") or "").lower()
    number = bill.findtext("number") or bill.findtext("billNumber")
    require(f"{kind}{number}-{bill.findtext('congress')}" == row["id"], "Bill identity mismatch")
    titles = {normalized(t.findtext("title", "")) for t in bill.findall("titles/item")
              if t.findtext("titleType", "").strip().casefold() == "official title as introduced"}
    titles.discard("")
    return next(iter(titles), "") if len(titles) <= 1 else None


def inventory():
    idx = json.loads(checked(PROJECTION / "index.json", INDEX_HASH))
    require(idx["inputs"] == MANIFEST_HASH, "Unexpected projection provenance")
    meta = json.loads(checked(BULK / "manifest.json", MANIFEST_HASH))
    archives = {(a["congress"], a["bill_type"]): a for a in meta["archives"]}
    seen = set()
    for c in range(115, 119):
        for k in ("hr", "s"):
            name = f"BILLSTATUS-{c}-{k}.jsonl"
            content = checked(PROJECTION / name, idx["files"][name])
            a = archives[c, k]
            raw_zip = checked(BULK / a["name"], a["sha256"])
            with ZipFile(io.BytesIO(raw_zip)) as archive:
                lines = content.splitlines()
                require(len(lines) == a["bills"] == len(archive.namelist()), "Inventory mismatch")
                for line in lines:
                    r = json.loads(line)
                    bill_id = r["id"]
                    require(r["congress"] == c and re.fullmatch(fr"{k}[1-9]\d*-{c}", bill_id)
                            and bill_id not in seen, f"Unexpected ID {bill_id}")
                    seen.add(bill_id)
                    key = bill_id.split("-")[0]
                    title = introduced(archive.read(f"BILLSTATUS-{c}{key}.xml"), r)
                    yield dict(id=bill_id, **classify(title, r["policy"], r["subjects"],
                                                     r["referrals"], "reserved number" in r["flags"]))
    require(len(seen) == 56626, "Incomplete inventory")


def build(out):
    rows = sorted(inventory(), key=lambda row: row["id"])
    summary = {field: Counter(r[field] for r in rows) for field in ("policy", "bill_type", "industry", "sector")}
    stats = dict(version=VERSION, bills=len(rows), counts=summary,
                 missing={f: sum(r[f] == UNKNOWN for r in rows) for f in FIELDS[1:-1]},
                 projection=INDEX_HASH, manifest=MANIFEST_HASH,
                 script=sha256(Path(__file__).read_bytes()).hexdigest())
    data = io.StringIO(newline="")
    writer = csv.DictWriter(data, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    payload = data.getvalue().encode("utf-8")
    stats["sha256"] = sha256(payload).hexdigest()
    out.mkdir(parents=True, exist_ok=True)
    for file, content in (("classification.tsv", payload),
                          ("coverage.json", (json.dumps(stats, sort_keys=True, indent=2) + "\n").encode())):
        path = out / file
        if path.exists():
            require(path.read_bytes() == content, f"Refusing to replace changed {path}")
        else:
            with path.open("xb") as f:
                f.write(content)
    print(stats["bills"], stats["sha256"], stats["missing"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    build(parser.parse_args().out)
