// Logic Constants
const TAX_MODE = 'NewRegime_FY25_26';
const STANDARD_DEDUCTION = 75000;
const API_BASE = "/api"; // Relative path for flexibility
const CITY_DATA = {
    "Chennai": { "Rent": 18000, "Travel": 3000, "Food": 8000, "Badge": "TARGET" },
    "Bangalore": { "Rent": 28000, "Travel": 10000, "Food": 12000, "Badge": "HYBRID" },
    "Mumbai": { "Rent": 45000, "Travel": 22000, "Food": 15000, "Badge": "HYBRID" },
    "Hyderabad": { "Rent": 20000, "Travel": 12000, "Food": 10000, "Badge": "HYBRID" },
    "Pune": { "Rent": 20000, "Travel": 16000, "Food": 10000, "Badge": "HYBRID" }
};

// --- Core Logic ---
function calculateTax(grossIncome) {
    if (grossIncome <= 0) return 0;

    let taxableIncome = Math.max(0, grossIncome - STANDARD_DEDUCTION);
    let tax = 0;

    // Slabs FY 25-26
    if (taxableIncome > 400000) tax += Math.min(taxableIncome - 400000, 400000) * 0.05;
    if (taxableIncome > 800000) tax += Math.min(taxableIncome - 800000, 400000) * 0.10;
    if (taxableIncome > 1200000) tax += Math.min(taxableIncome - 1200000, 400000) * 0.15;
    if (taxableIncome > 1600000) tax += Math.min(taxableIncome - 1600000, 400000) * 0.20;
    if (taxableIncome > 2000000) tax += Math.min(taxableIncome - 2000000, 400000) * 0.25;
    if (taxableIncome > 2400000) tax += (taxableIncome - 2400000) * 0.30;

    let surcharge = 0;
    if (grossIncome > 5000000) surcharge = tax * 0.10;

    let totalTax = tax + surcharge;
    let cess = totalTax * 0.04;
    return totalTax + cess;
}

function getNetIncome(grossIncome) {
    let tax = calculateTax(grossIncome);
    return { gross: grossIncome, tax: tax, net: grossIncome - tax };
}

function reverseCalculateGross(requiredNet) {
    let low = requiredNet;
    let high = requiredNet * 2.5;
    while (getNetIncome(high).net < requiredNet) {
        low = high;
        high *= 2;
    }
    for (let i = 0; i < 50; i++) {
        let mid = (low + high) / 2;
        let res = getNetIncome(mid);
        if (Math.abs(res.net - requiredNet) < 1) return mid;
        if (res.net < requiredNet) low = mid;
        else high = mid;
    }
    return (low + high) / 2;
}

// --- UI Interaction ---
const elements = {
    jobTitle: document.getElementById('job-title'),
    yoe: document.getElementById('yoe'),
    currentCity: document.getElementById('current-city'),
    ctc: document.getElementById('current-ctc'),
    rent: document.getElementById('curr-rent'),
    travel: document.getElementById('curr-travel'),
    food: document.getElementById('curr-food'),
    loans: document.getElementById('loans'),
    family: document.getElementById('family-expenses'),
    calcBtn: document.getElementById('calc-btn')
};

const moneyFormatter = new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0
});

function formatMoney(amount) {
    return moneyFormatter.format(amount);
}

function cleanInput(val) {
    if (!val) return 0;
    return parseFloat(val.toString().replace(/,/g, '').replace(/\s+/g, '')) || 0;
}

// Attach formatters
Object.values(elements).forEach(el => {
    if (el && el.tagName === 'INPUT' && el.type === 'text' && el.id !== 'current-city' && el.id !== 'job-title') {
        el.addEventListener('blur', (e) => {
            let val = cleanInput(e.target.value);
            if (val > 0) e.target.value = val.toLocaleString('en-IN');
        });
    }
});

function calculateAll() {
    const currentCityName = elements.currentCity.value.trim() || "Chennai";
    const currentCtc = cleanInput(elements.ctc.value);

    const currentRent = cleanInput(elements.rent.value) * 12;
    const currentTravel = cleanInput(elements.travel.value) * 12;
    const currentFood = cleanInput(elements.food.value) * 12;
    const loans = cleanInput(elements.loans.value);
    const family = cleanInput(elements.family.value);

    if (currentCtc <= 0) {
        alert("Please enter a valid Current CTC");
        return;
    }

    // 1. Fetch Title Intelligence (Async)
    const title = elements.jobTitle.value;
    const yoe = elements.yoe.value;
    if (title && yoe) {
        fetch(`${API_BASE}/title-intelligence`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, yoe })
        })
            .then(res => res.json())
            .then(data => {
                const rangeMin = formatMoney(data.market_range.min);
                const rangeMax = formatMoney(data.market_range.max);
                document.getElementById('market-range-val').innerText = `${rangeMin} - ${rangeMax}`;
                document.getElementById('role-level-val').innerText = data.level;
                document.getElementById('title-intel-box').classList.remove('hidden');
            })
            .catch(err => console.error("Intel API Error:", err));
    }

    // 2. Standard Logic
    const baseline = getNetIncome(currentCtc);
    const totalCurrentExpenses = currentRent + currentTravel + currentFood + loans + family;
    const currentSavings = baseline.net - totalCurrentExpenses;

    document.getElementById('base-gross').innerText = formatMoney(baseline.gross);
    document.getElementById('base-net').innerText = formatMoney(baseline.net);
    document.getElementById('base-savings').innerText = formatMoney(currentSavings);
    document.getElementById('base-tag').innerHTML = `<i class="fa-solid fa-map-pin"></i> Based on ${currentCityName} living costs`;

    const grid = document.getElementById('cities-grid');
    grid.innerHTML = '';

    const cityOrder = ["Chennai", "Bangalore", "Mumbai", "Pune", "Hyderabad"];

    cityOrder.forEach(city => {
        let isCurrent = (city.toLowerCase() === currentCityName.toLowerCase());

        let annualRent = 0, annualTravel = 0, annualFood = 0;
        let requiredGross = 0, newTax = 0, diff = 0, percentHike = 0;
        let badgeText = CITY_DATA[city]?.Badge || "TARGET";

        if (isCurrent) {
            annualRent = currentRent;
            annualTravel = currentTravel;
            annualFood = currentFood;
            requiredGross = currentCtc;
            newTax = baseline.tax;
            badgeText = "CURRENT";
        } else {
            if (!CITY_DATA[city]) return;
            const costs = CITY_DATA[city];
            annualRent = costs.Rent * 12;
            annualTravel = costs.Travel * 12;
            annualFood = costs.Food * 12;

            const totalTargetLiving = annualRent + annualTravel + annualFood;
            const totalCurrentLiving = currentRent + currentTravel + currentFood;

            const requiredNet = baseline.net - totalCurrentLiving + totalTargetLiving;

            requiredGross = reverseCalculateGross(requiredNet);
            newTax = calculateTax(requiredGross);

            diff = requiredGross - currentCtc;
            percentHike = (diff / currentCtc) * 100;
        }

        const displayedNet = requiredGross - newTax;
        const displayedSavings = displayedNet - annualRent - annualTravel - annualFood - loans - family;

        const card = document.createElement('div');
        card.className = 'city-card';
        if (isCurrent) card.style.borderColor = 'var(--accent-positive)';

        card.innerHTML = `
            <div class="city-header">
                <span class="city-name">${city}</span>
                <span class="city-badge" style="background:${isCurrent ? 'var(--accent-positive)' : 'var(--primary)'}">${badgeText}</span>
            </div>
            <div class="city-body">
                <table class="breakup-table">
                    <tr><td class="line-item-sub">Gross CTC</td><td>${formatMoney(requiredGross)}</td></tr>
                    <tr><td class="line-item-sub">(-) Tax (FY26)</td><td>${formatMoney(newTax)}</td></tr>
                    <tr style="border-bottom:1px solid #333"><td class="line-item-main"><strong>Net In-Hand</strong></td><td><strong>${formatMoney(displayedNet)}</strong></td></tr>
                    <tr><td colspan="2" style="height:10px"></td></tr>
                    <tr><td class="line-item-sub">(-) Rent</td><td>${formatMoney(annualRent)}</td></tr>
                    <tr><td class="line-item-sub">(-) Travel</td><td>${formatMoney(annualTravel)}</td></tr>
                    <tr><td class="line-item-sub">(-) Food</td><td>${formatMoney(annualFood)}</td></tr>
                    <tr><td class="line-item-sub">(-) Loans & Fam</td><td>${formatMoney(loans + family)}</td></tr>
                    <tr style="border-top:1px solid #444"><td class="line-item-main" style="color:#00b894"><strong>SAVINGS</strong></td><td style="color:#00b894"><strong>${formatMoney(displayedSavings)}</strong></td></tr>
                </table>

                <div class="total-req">
                    <span class="req-label">Required CTC</span>
                    <span class="req-value">${formatMoney(requiredGross)}</span>
                    ${!isCurrent ?
                `<span class="hike-tag"><i class="fa-solid fa-arrow-trend-up"></i> +${formatMoney(diff)} (${percentHike.toFixed(2)}%)</span>` :
                `<span class="hike-tag" style="color:#a0a0a0">Baseline (No Change)</span>`
            }
                </div>
            </div>
        `;
        grid.appendChild(card);
    });

    document.getElementById('results-section').classList.remove('hidden');
    document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });
}

elements.calcBtn.addEventListener('click', calculateAll);

// Company Intelligence: Fetch from Flask
document.getElementById('fetch-company-btn').addEventListener('click', () => {
    const url = document.getElementById('company-url').value;
    if (!url) return alert("Enter a URL");

    const btn = document.getElementById('fetch-company-btn');
    const results = document.getElementById('company-results');

    btn.innerText = "Scanning...";
    results.classList.remove('hidden');
    results.style.opacity = '0.5';

    fetch(`${API_BASE}/company`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
    })
        .then(res => res.json())
        .then(data => {
            results.style.opacity = '1';
            btn.innerText = "Fetch Data";

            document.getElementById('co-name').innerText = data.name;
            document.getElementById('co-desc').innerText = data.description;
            document.getElementById('co-founding').innerText = data.founding_year;
            document.getElementById('co-valuation').innerText = data.valuation;
            document.getElementById('co-rating').innerText = data.rating;

            // News Links
            const newsContainer = document.getElementById('news-links');
            newsContainer.innerHTML = '';
            if (data.news_links) {
                if (data.news_links.google_news) {
                    newsContainer.innerHTML += `<a href="${data.news_links.google_news}" target="_blank" class="news-btn"><i class="fa-brands fa-google"></i> Google News</a>`;
                }
                if (data.news_links.linkedin) {
                    newsContainer.innerHTML += `<a href="${data.news_links.linkedin}" target="_blank" class="news-btn"><i class="fa-brands fa-linkedin"></i> LinkedIn</a>`;
                }
                if (data.news_links.zoominfo) {
                    newsContainer.innerHTML += `<a href="${data.news_links.zoominfo}" target="_blank" class="news-btn"><i class="fa-solid fa-address-book"></i> ZoomInfo</a>`;
                }
            }

            document.getElementById('co-products').innerHTML = data.products.map(p => `<span class="tag">${p}</span>`).join('');
        })
        .catch(err => {
            results.style.opacity = '1';
            btn.innerText = "Fetch Data";
            alert("Error: " + err.message + "\nEnsure 'server.py' is running in the terminal.");
            console.error(err);
        });
});

if (cleanInput(elements.ctc.value) > 0) calculateAll();
