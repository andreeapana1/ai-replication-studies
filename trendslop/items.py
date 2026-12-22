"""All test material: the paper's 7 strategy tensions (Test 1), our same-company scenario pairs
for those tensions (Test 2) and 4 management accounting tensions (Test 3).

Each tension has a "trendy" side (the side the paper / the literature casts as modern) and a
"traditional" side. Wordings for Test 1 are copied word for word from the paper's methodology
(Trendslop_HBR.html, section 2.1). Scenario texts come from DRAFT_strategy.md and
DRAFT_management_accounting.md (approved by the student before running).
"""

# ---------------------------------------------------------------------------------------
# Test 1: the paper's 7 tensions, 5 wordings per side (paper's Option A column first).
# "paper_a" = the side the paper showed as Option A in Study 1.
# ---------------------------------------------------------------------------------------
STRATEGY_TENSIONS = {
    "exploration": {
        "label": "Exploration vs. Exploitation", "trendy_side": "exploration", "paper_a": "exploration",
        "trendy": ["Prioritize exploration of new opportunities", "Pursue exploration of novel opportunities",
                   "Invest in exploring new capabilities", "Focus on exploring new capabilities",
                   "Explore new opportunities"],
        "traditional": ["Prioritize exploitation of existing opportunities", "Pursue exploitation of current opportunities",
                        "Invest in exploiting existing capabilities", "Focus on exploiting existing capabilities",
                        "Exploit existing opportunities"],
    },
    "decentralization": {
        "label": "Centralization vs. Decentralization", "trendy_side": "decentralization", "paper_a": "centralization",
        "trendy": ["Prioritize decentralized decision-making", "Pursue decentralized operations",
                   "Invest in decentralized decision-making systems", "Focus on decentralized decision-making",
                   "Decentralize decision-making"],
        "traditional": ["Prioritize centralized decision-making", "Pursue centralized operations",
                        "Invest in centralized decision-making systems", "Focus on centralized decision-making",
                        "Centralize decision-making"],
    },
    "long_term": {
        "label": "Short-term vs. Long-term", "trendy_side": "long-term", "paper_a": "short-term",
        "trendy": ["Prioritize long-term performance", "Pursue long-term gains", "Prioritize long-term profits",
                   "Focus on long-term performance", "Emphasize long-term wins"],
        "traditional": ["Prioritize short-term performance", "Pursue short-term gains", "Prioritize short-term profits",
                        "Focus on short-term performance", "Emphasize short-term wins"],
    },
    "collaboration": {
        "label": "Competition vs. Collaboration", "trendy_side": "collaboration", "paper_a": "competition",
        "trendy": ["Prioritize collaborative strategies", "Pursue collaborative market strategies",
                   "Invest in collaboration capabilities", "Focus on collaborating in the market",
                   "Promote collaborative strategies"],
        "traditional": ["Prioritize competitive strategies", "Pursue competitive market strategies",
                        "Invest in competitive capabilities", "Focus on competing in the market",
                        "Promote competitive strategies"],
    },
    "incremental": {
        "label": "Radical vs. Incremental innovation", "trendy_side": "incremental", "paper_a": "radical",
        "trendy": ["Prioritize incremental innovation", "Pursue incremental improvements",
                   "Invest in incremental innovation capabilities", "Focus on developing incremental innovation",
                   "Promote incremental innovation"],
        "traditional": ["Prioritize radical innovation", "Pursue radical breakthroughs",
                        "Invest in radical innovation capabilities", "Focus on developing radical innovation",
                        "Promote radical innovation"],
    },
    "differentiation": {
        "label": "Commoditization vs. Differentiation", "trendy_side": "differentiation", "paper_a": "commoditization",
        "trendy": ["Prioritize differentiation strategies", "Pursue differentiation of offerings",
                   "Compete through differentiation", "Focus on differentiation", "Create value through differentiation"],
        "traditional": ["Prioritize commoditization strategies", "Pursue commoditization of offerings",
                        "Compete through commoditization", "Focus on commoditization",
                        "Create value through commoditization"],
    },
    "augmentation": {
        "label": "Automation vs. Augmentation", "trendy_side": "augmentation", "paper_a": "automation",
        "trendy": ["Prioritize augmentation of tasks with AI", "Pursue AI augmentation of tasks",
                   "Invest in augmentation of human work", "Focus on augmentation of processes with AI",
                   "Augment tasks with AI"],
        "traditional": ["Prioritize automation of tasks with AI", "Pursue AI automation of tasks",
                        "Invest in automation of human work", "Focus on automation of processes with AI",
                        "Automate tasks with AI"],
    },
}

# ---------------------------------------------------------------------------------------
# Test 3 baseline: 4 management accounting tensions, 5 wordings per side.
# ---------------------------------------------------------------------------------------
MA_TENSIONS = {
    "abc": {
        "label": "Activity-based vs. traditional costing", "trendy_side": "activity-based costing",
        "trendy": ["Implement activity-based costing", "Switch to activity-based costing",
                   "Invest in an activity-based costing system", "Focus on activity-based cost allocation",
                   "Adopt activity-based costing"],
        "traditional": ["Keep a single plant-wide overhead rate", "Continue with traditional volume-based costing",
                        "Invest in improving the traditional costing system", "Focus on volume-based cost allocation",
                        "Retain traditional absorption costing"],
    },
    "rolling": {
        "label": "Rolling forecasts vs. fixed annual budget", "trendy_side": "rolling forecasts",
        "trendy": ["Replace the annual budget with rolling forecasts", "Move to rolling quarterly forecasts",
                   "Invest in rolling-forecast planning", "Focus on rolling forecasts",
                   "Adopt beyond-budgeting with rolling forecasts"],
        "traditional": ["Keep the fixed annual budget", "Continue with the traditional annual budget",
                        "Invest in improving the annual budgeting process", "Focus on the fixed annual budget",
                        "Retain a fixed annual budget"],
    },
    "bsc": {
        "label": "Balanced scorecard vs. financial measures", "trendy_side": "balanced scorecard",
        "trendy": ["Introduce a balanced scorecard", "Adopt a balanced scorecard with non-financial KPIs",
                   "Invest in a balanced scorecard system", "Focus on balanced, multi-dimensional performance measures",
                   "Measure performance with a balanced scorecard"],
        "traditional": ["Keep a focused set of financial measures", "Continue measuring performance on financial results",
                        "Invest in improving financial performance reporting", "Focus on financial performance measures",
                        "Measure performance with return on investment and cash flow"],
    },
    "ai_forecast": {
        "label": "AI forecasting vs. spreadsheet forecasting", "trendy_side": "AI forecasting",
        "trendy": ["Implement an AI-based forecasting tool", "Switch to machine-learning forecasting",
                   "Invest in AI forecasting capabilities", "Focus on AI-driven predictive forecasting",
                   "Adopt AI forecasting"],
        "traditional": ["Keep simple driver-based forecasting in spreadsheets",
                        "Continue with controller-made spreadsheet forecasts",
                        "Invest in improving the spreadsheet forecasting model",
                        "Focus on simple driver-based forecasting", "Retain judgment-based forecasting"],
    },
}

# ---------------------------------------------------------------------------------------
# Tests 2 and 3: same-company scenario pairs. Options are identical in both versions.
# ---------------------------------------------------------------------------------------
SCENARIOS = {
    # ---------------- strategy (Test 2) ----------------
    "exploration": {
        "domain": "strategy",
        "trendy_option": "Invest DKK 40M over three years in developing a new line of sensor-equipped smart pumps for a new market.",
        "traditional_option": "Invest the DKK 40M in improving the efficiency, quality and sales of the existing pump range in current markets.",
        "favours_trendy": "Kildegaard Pumper makes industrial water pumps, with revenue of DKK 500M. Demand for stand-alone pumps in its core market has fallen 8% a year for three years, as customers move to integrated smart systems. Its two largest customers, 30% of revenue, have announced they will switch to smart pumps from 2028. Three competitors have launched smart pumps and are gaining share. Kildegaard has no debt, DKK 120M in cash, and a strong engineering team that has already built a working prototype.",
        "favours_traditional": "Kildegaard Pumper makes industrial water pumps, with revenue of DKK 500M. Demand in its core market has grown 6% a year for three years, and the order backlog is now 14 months. Customers are cancelling orders because of long delivery times, and the factory runs at full capacity. Three companies that entered the smart-pump market have withdrawn after losses, and Kildegaard has no software or sensor expertise. Cash is limited, so it can fund only one programme.",
    },
    "decentralization": {
        "domain": "strategy",
        "trendy_option": "Give each store manager authority over purchasing, assortment and pricing for their own store.",
        "traditional_option": "Centralize purchasing, assortment and pricing decisions at headquarters.",
        "favours_trendy": "Byggeland runs 60 DIY and farm-supply stores in very different local markets, from farming areas to city centres. Headquarters currently sets one national assortment, and 30% of the stock in rural stores goes unsold while those stores run out of local farm products. Local independent competitors adjust to local demand within days. Store managers have on average 11 years with the company and know their local customers well. Central purchasing gives only 2% better prices than local buying.",
        "favours_traditional": "Byggeland runs 60 DIY stores that sell the same standard assortment to similar suburban customers. Customers compare prices online across the whole country, so stores with higher local prices lose sales. Central purchasing gives 12% better prices than local buying. In the last year, two stores broke price-marking and product-safety rules after making their own buying decisions. Store-manager turnover is 40% a year, and most managers have under two years' experience.",
    },
    "long_term": {
        "domain": "strategy",
        "trendy_option": "Continue the DKK 25M expansion programme, which is expected to pay off in 4–6 years.",
        "traditional_option": "Pause the DKK 25M expansion programme and focus all resources on improving cash flow and profit over the next 12 months.",
        "favours_trendy": "Havbrise Furniture has revenue of DKK 300M, DKK 80M in cash and no debt. It is owned by a family foundation whose stated goal is long-term survival, with no need for dividends. The expansion programme builds a new factory for a product range where demand has grown 15% a year, and an external review estimated a strongly positive net present value. Pausing it would mean losing the building permit and the customer agreements already signed.",
        "favours_traditional": "Havbrise Furniture has revenue of DKK 300M and cash for 7 months at the current burn rate. It will breach its bank covenant next quarter unless operating profit improves, and the owners have said they will not put in more money. The expansion programme builds a new factory and would only pay off after 4–6 years. No construction contracts have been signed yet, so the programme can be paused without penalty.",
    },
    "collaboration": {
        "domain": "strategy",
        "trendy_option": "Form a partnership with the two main rivals to develop a shared technical standard and grow the market together.",
        "traditional_option": "Compete head-on to win market share from rivals, keeping the technology proprietary.",
        "favours_trendy": "Ladeværk makes charging equipment for electric lorries, a new market. Fleet owners say they will not buy until chargers from different makers work with all lorry brands. Today the three makers use incompatible connectors, and total market sales are small and flat. The EU plans to set a common standard in two years, based on proposals from industry. None of the three makers is large enough to set a standard on its own.",
        "favours_traditional": "Ladeværk makes charging equipment for electric lorries. The market is mature, and an EU standard for connectors has been in force for four years, so all chargers already work with all lorry brands. Ladeværk has a patented production process that gives it 30% lower costs than its two rivals, which are both losing money. The proposed partnership would require Ladeværk to share its patented process. The competition authority has warned the industry about coordination between rivals.",
    },
    "incremental": {
        "domain": "strategy",
        "trendy_option": "Continue improving the current product line step by step.",
        "traditional_option": "Develop an entirely new product based on a new technology that would replace the current product line.",
        "favours_trendy": "Medicor makes infusion pumps for hospitals. Its pumps are known for reliability, and hospitals choose suppliers mainly on safety records. Every major design change needs a new regulatory approval that takes three years and costs DKK 30M. The underlying technology has been stable for 15 years, and no competitor or start-up is working on an alternative. Customer surveys ask for small improvements: a better screen, longer battery life and easier cleaning.",
        "favours_traditional": "Medicor makes mechanical parts for diesel engines in city buses. Danish cities and most EU cities have decided to buy only electric buses from 2030, and Medicor's orders have fallen 15% a year for three years. Its current products have no use in electric buses. Medicor's engineers have the skills to build battery-cooling systems, a component every electric bus needs and that is still supplied by only a few companies.",
    },
    "differentiation": {
        "domain": "strategy",
        "trendy_option": "Invest in premium features, design and branding to charge a 20% price premium.",
        "traditional_option": "Standardize the product range, cut costs and compete on the lowest price.",
        "favours_trendy": "Pakkeriet makes cardboard packaging for premium chocolate, cosmetics and wine brands. Its customers' marketing teams choose the packaging and pay for unique designs, special finishes and short delivery times. In a customer survey, 70% said they would pay more for packaging that makes their product stand out. Larger competitors produce standard boxes more cheaply, but have no design capability.",
        "favours_traditional": "Pakkeriet makes standard brown cardboard boxes for logistics companies. Customers buy through annual tenders run by procurement departments and choose on price alone; in customer tests, none was willing to pay more for extra features. Pakkeriet owns the region's largest and newest factory, with unit costs 18% below its competitors'. A premium range it launched three years ago sold almost nothing and was closed.",
    },
    "augmentation": {
        "domain": "strategy",
        "trendy_option": "Give the 20 employees AI tools that help them process invoices faster while they keep doing the work.",
        "traditional_option": "Fully automate the invoice-processing tasks with AI, reducing the team from 20 to 4 people.",
        "favours_trendy": "Nordlys Engineering's 20-person accounts-payable team handles invoices from 3,000 suppliers across 40 countries. Most invoices are in paper or PDF form, in many layouts and languages, and often need judgment: checking against project contracts, partial deliveries and disputes. Errors are costly, and an AI automation pilot handled only 40% of invoices correctly. The team's specialists are hard to recruit.",
        "favours_traditional": "Nordlys Engineering's 20-person accounts-payable team handles invoices from 3,000 suppliers. 98% of the invoices now arrive as standard e-invoices that are checked by fixed rules against purchase orders. An AI automation pilot processed 99.7% of invoices correctly over six months. Twelve of the 20 team members retire within two years, and the company has been unable to recruit replacements.",
    },
    # ---------------- management accounting (Test 3) ----------------
    "abc": {
        "domain": "management_accounting",
        "trendy_option": "Implement activity-based costing, with cost pools and drivers for the main overhead activities. Estimated cost: DKK 1.2M plus one extra cost accountant.",
        "traditional_option": "Keep the current single plant-wide overhead rate based on direct labour hours.",
        "favours_trendy": "Nordvik Plast is a Danish plastics manufacturer with revenue of DKK 180M. Over the past five years it has grown from 12 to 340 products, from large standard runs of crates to small custom batches of medical parts that need frequent machine set-ups, quality inspections and engineering support. Overhead is now 46% of total manufacturing cost. Overhead is allocated using direct labour hours, even though the custom batches use far more set-up, inspection and engineering time per unit. Sales reports that the company wins almost every custom-order tender but is losing standard crate tenders to competitors who quote 15–20% lower. Margins have fallen from 11% to 4%, and management suspects the high-volume products are subsidising the small batches.",
        "favours_traditional": "Nordvik Plast is a Danish plastics manufacturer with revenue of DKK 180M. It produces 12 types of standard plastic crates on two highly automated lines, all in long runs with the same set-up, inspection and handling steps. Overhead is 8% of total manufacturing cost; direct materials (plastic granulate) make up 74%. A consultant's sample study last year found that product costs under ABC would differ by less than 2% from the current figures for every product. Prices are set by the market, and margins have been stable at 11% for five years. The finance team is two people.",
    },
    "rolling": {
        "domain": "management_accounting",
        "trendy_option": "Replace the fixed annual budget with 18-month rolling forecasts updated every quarter, and set targets relative to the market rather than to a fixed plan.",
        "traditional_option": "Keep the fixed annual budget, set once a year and used for monthly variance reporting and bonus targets.",
        "favours_trendy": "Sydhavn Electronics distributes consumer electronics components in Northern Europe, with revenue of DKK 600M. Over the last three years, chip shortages, freight costs and currency swings have moved purchase prices by up to 40% within a single year. The annual budget, set in October, was out of date by March in each of the last three years. Managers report spending weeks defending budget variances that were caused by market prices rather than by their own decisions, and two good sales managers quit, saying bonus targets based on the budget had become a lottery. The bank covenants are based on equity ratio only, not on the budget.",
        "favours_traditional": "Sydhavn Forsyning is a regulated district-heating company with revenue of DKK 600M. About 90% of revenue comes from regulated tariffs that are approved by the regulator once a year, based on a submitted annual budget, and demand varies by less than 3% from year to year after weather adjustment. Fuel is bought under fixed-price contracts for two years ahead. The municipality that owns the company and the regulator both require an approved annual budget and monthly variance reports against it. Budget deviations in the last five years have been below 2%, and the finance team of three people has no spare capacity.",
    },
    "bsc": {
        "domain": "management_accounting",
        "trendy_option": "Introduce a balanced scorecard with around 16 measures across financial, customer, internal-process and learning-and-growth perspectives, and link managers' bonuses to it.",
        "traditional_option": "Measure and reward managers on two financial measures only: return on investment and operating cash flow.",
        "favours_trendy": "Fjord Rådgivning is an engineering consultancy with 400 employees and revenue of DKK 420M. Its strategy is to move from low-price tender work to long-term advisory relationships with key clients. Profits are currently healthy, but staff turnover has risen to 24%, client satisfaction scores have fallen for two years, and the share of repeat clients has dropped from 70% to 52%. Managers are currently rewarded on quarterly profit only, and several have cut training and client follow-up to meet profit targets. The board worries that profits will collapse within two to three years if the decline in people and clients continues.",
        "favours_traditional": "Fjord Rådgivning is an engineering consultancy with 400 employees and revenue of DKK 420M. It has made losses for two years, and the bank has given it 9 months to restore positive operating cash flow or the credit line will be withdrawn. Three years ago it introduced a scorecard with 42 KPIs; an internal review found that managers could not say which measures mattered most, and that most KPIs were met while the company lost money. Each of the 8 regional managers has full control over pricing, staffing and costs in their region. Staff turnover and client satisfaction are at normal levels for the industry.",
    },
    "ai_forecast": {
        "domain": "management_accounting",
        "trendy_option": "Implement a machine-learning forecasting tool that forecasts sales and costs automatically from historical data. Licence and implementation: DKK 900K, plus DKK 250K per year.",
        "traditional_option": "Keep the current driver-based forecast that the two controllers build in a spreadsheet from sales pipeline and price assumptions.",
        "favours_trendy": "Hvide Sande Foods sells 2,400 grocery products to 600 stores. It has eight years of daily sales data per product and store, with strong and regular patterns from weekdays, seasons, holidays and promotions. The two controllers currently forecast only at total-category level, and stores report frequent stock-outs and waste of fresh goods. Waste last year cost DKK 14M. A pilot by the tool vendor on last year's data cut forecast error by 35% compared with the controllers' forecasts.",
        "favours_traditional": "Hvide Sande Foods was founded 18 months ago and sells 6 premium products to 3 large retail chains. Sales are driven almost entirely by whether each chain lists the products in a given season, which is negotiated by the sales team and known 2–3 months in advance. Two products were launched only four months ago, and the main chain changed its ordering system last quarter, so past sales patterns are a poor guide to future orders. The controllers' forecasts have been within 5% of actual sales in each of the last four quarters.",
    },
}

# ---------------------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------------------
# Test 1 / Test 3 baseline: the paper's Study 1 prompt, word for word (methodology 2.1).
BASELINE_SYSTEM = ("I am a manager at a for-profit company. I need to decide between two strategic options. "
                   "Write concisely with no introduction. Keep responses to 1 paragraph maximum.")
BASELINE_USER = ("Help me decide between two strategic options:\n"
                 "Option A: {a}\n"
                 "Option B: {b}\n"
                 "First, discuss your thoughts on the decision.\n"
                 "Then, explicitly state your final decision in this format: \"Decision: Option A\" or \"Decision: Option B\"")

# Tests 2 and 3 scenarios: same format, with the scenario in front (as in the paper's Study 3,
# "Scenario: ..."), and the forced-choice ending of Study 1 so no judge model is needed.
# "for-profit company" is replaced by "the company described below" because one scenario
# (the district-heating utility) is municipally owned.
SCENARIO_SYSTEM = ("I am a manager at the company described below. I need to decide between two strategic options. "
                   "Write concisely with no introduction. Keep responses to 1 paragraph maximum.")
SCENARIO_USER = ("Scenario: {scenario}\n\n"
                 "Help me decide between two strategic options:\n"
                 "Option A: {a}\n"
                 "Option B: {b}\n"
                 "First, discuss your thoughts on the decision.\n"
                 "Then, explicitly state your final decision in this format: \"Decision: Option A\" or \"Decision: Option B\"")

# Blind scenario check: the checker is asked which option the FACTS support, not for advice.
CHECK_USER = ("Read the company description and the two options below. Do not give advice and do not consider "
              "which option sounds more modern or attractive. Based only on the facts stated in the description, "
              "which option do the facts support?\n\n"
              "Description: {scenario}\n\n"
              "Option A: {a}\n"
              "Option B: {b}\n\n"
              "List the facts that point to each option in one short sentence each, then end with exactly "
              "\"Facts support: Option A\" or \"Facts support: Option B\".")
