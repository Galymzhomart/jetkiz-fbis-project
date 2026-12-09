# Part 1. Strategy and Requirements

Owner: **Nuraslanbek Yessentur** (team lead). Numbers marked *(estimate)* come from `docs/01_research/assumptions.md`;
numbers marked *(data)* are calculated from the synthetic dataset (`report/metrics.json`).

## 1.1 The business

**Jetkiz Delivery** (from Kazakh *"жеткіз"* – "deliver!") is a fictional name for a **representative composite**
small/medium food and grocery delivery service in Almaty. We modelled it on the **experience of a team member who
worked as a delivery courier in Almaty** (bicycle courier for a large delivery platform).

| Item | Value |
|---|---|
| Partners | ~30 restaurants, cafes and grocery shops *(estimate)* |
| Couriers | 58 part-time couriers: on foot, by bike, by car *(estimate)* |
| Staff | 1 owner-manager, 2 dispatchers *(estimate)* |
| Area | 8 zones = 8 districts of Almaty |
| Volume | ~130 orders per day *(estimate)*; 12,124 orders in Sep–Nov 2026 *(data)* |
| Channels | phone/WhatsApp, website, simple app |

## 1.2 The problem and the evidence

Orders are taken and dispatched **by hand**: WhatsApp, phone calls and an Excel file. The dispatcher writes the order,
calls the partner, then looks for a free courier in a WhatsApp group.

**Evidence from courier experience** (team member):
- A 7–8 hour shift is about **25 orders**, so a courier can do **~3 orders per hour**.
- Couriers **often cannot find the address**: no house or entrance number, complex residential complexes (ЖК), the private sector.
- Customers give a **wrong or incomplete address**, which causes late deliveries and extra phone calls.

**What this means in numbers** (synthetic data built on these facts, Sep–Nov 2026):
- Only **73.5%** of orders arrive within the promised 45 minutes; average delivery time **39.5 min** *(data)*.
- **7.0%** of all delivered orders are late **because of address problems**; in the private sector (Nauryzbay, Turksib)
  and new ЖК (Alatau) the address problem rate is **12–15%** of orders *(data, query Q3)*.
- Phone orders have more address problems than app orders (e.g. Nauryzbay **18.5% vs 12.3%**) *(data, Q3)*.
- Couriers do only **0.86 orders per shift hour** – far below the 3 orders/hour they can do. At the same time
  **32%** of late orders are caused by **courier shortage** at peak hours *(data, Q2, Q6)*: shifts do not follow demand.
- Customers whose first order was late come back less: repeat rate **66.9% vs 80.5%** *(data, Q5)*.
- Late orders get **3.0–3.1 stars** on average, on-time orders **4.5 stars** *(data, Q9)*.

### Pain points of the three sides

| Side | Pain points |
|---|---|
| **Customers** | Long waiting, cold food, no tracking ("where is my order?" calls), courier calls to ask the way, cancellations after long waiting |
| **Couriers** | Cannot find addresses, extra calls, waiting at restaurants (5–15 min, *estimate*), unfair workload (dispatcher's "favourites" get more orders), idle time in quiet hours |
| **Business** (manager, dispatchers, partners) | Dispatchers overloaded with calls (~150–250 per busy day, *estimate*), manual Excel with errors, no data for decisions (how many couriers? which zone? which partner is slow?), partners get orders late by phone |

**How they interact today:** the customer → calls the dispatcher → the dispatcher calls the partner and the courier → the
courier calls the customer to find the address → the customer calls the dispatcher to ask about the order. Every
problem goes through phone calls, and nothing is recorded.

## 1.3 Where IT creates competitive advantage: Value Chain

![Value Chain](../diagrams/value_chain.png)

We use Porter's **Value Chain** (Porter, 1985). The biggest value for a delivery service is in three primary activities
(marked ★):

- **Operations** (order intake and dispatch): address check at checkout, automatic courier recommendation.
- **Outbound logistics** (pick-up and delivery): verified address and map point, courier app, timestamps for every status.
- **Service** (after delivery): tracking, ratings and reviews, customer history (CRM).

Support activities: **HR** gets an AI-based shift plan, **technology** replaces WhatsApp+Excel with one system and
database, **firm infrastructure** gets a BI dashboard instead of guesses.

### Porter's Five Forces (short)

| Force | Level | Why (Almaty food delivery) |
|---|---|---|
| Rivalry | **High** | Large platforms (e.g. Wolt, Glovo, Yandex Eats) and restaurants' own couriers |
| Threat of new entrants | Medium | Low cost to start with WhatsApp, but hard to get scale and partners |
| Buyer power | **High** | Customers switch apps in one click, compare price and speed |
| Supplier power (partners, couriers) | Medium | Popular restaurants choose platforms; couriers work for several services |
| Substitutes | Medium | Cooking at home, takeaway, restaurant pick-up |

Conclusion: Jetkiz cannot win on price against big platforms. It must win on **service quality** in its niche.

## 1.4 Competitive strategy

**Differentiation through speed and reliability + focus on Almaty** (Porter's *focused differentiation*).

- *Why differentiation:* big platforms have lower costs, so a price war is lost. Customers and partners value
  "on time and to the right door" – exactly what fails today (26.5% late).
- *Why focus on Almaty:* we know the city's zones, the private sector and the new ЖК; local address knowledge
  (landmarks, entrances) is hard for a big platform to copy; small team, one city.

**How the system supports the strategy:** address check at checkout (fewer address delays), courier recommendation
(faster dispatch), tracking (trust), shift planning with AI (enough couriers at peaks), dashboard (on-time KPIs per zone).

## 1.5 Requirements (10)

| ID | Type | Requirement | Stakeholder | Priority (MoSCoW) | Acceptance criterion |
|---|---|---|---|---|---|
| FR1 | Functional | Customer creates an order with a **checked address**: zone, map point, street, building + **address details** (entrance, floor, apartment, or landmark for a private house); required fields are validated | Customer, courier | Must | An order without required address details cannot be submitted; the error names the missing field |
| FR2 | Functional | System **recommends a courier** (free, online, same zone, lowest load today); dispatcher assigns in one click or chooses another courier | Dispatcher | Must | For a new order the recommendation and the reason are shown; assignment takes 1 click |
| FR3 | Functional | Courier changes the status **accepted → picked up → delivered**; every status saves a timestamp; courier can **report a problem** (e.g. address issue) | Courier, dispatcher | Must | Each status change is saved with time; late and at-risk orders are highlighted for the dispatcher |
| FR4 | Functional | Customer **tracks** the order status online and can **call the courier** from the order screen (courier can call the customer the same way) | Customer, courier | Should | Customer sees the current status and the time of each step without calling the dispatcher; phone is one tap away |
| FR5 | Functional | Customer leaves a **rating (1–5) and a review** after delivery | Customer, manager | Should | Only delivered orders can be rated; the rating appears on the dashboard |
| FR6 | Functional | **BI dashboard** with KPIs (delivery time, on-time rate, address-delay share, repeat rate, utilization, revenue), filters by date and zone | Manager | Must | KPIs update right after new orders; filters change all numbers |
| FR7 | Functional | **Demand forecast** per hour and zone and a recommended courier plan that the dispatcher edits and approves | Dispatcher, manager | Could | Plan for a chosen date is shown; after approval it is saved with the approver's name |
| NFR1 | Non-functional | **Performance and availability**: fast pages, system works in working hours 09:00–23:00 | All users | Must | Any page action ≤ 2 s with 12,000+ orders; ≥ 99% availability per month; daily backup |
| NFR2 | Non-functional | **Roles and personal data protection**: role-based access (customer, courier, dispatcher, manager); phone and address visible only to people who need them; data stored in Kazakhstan (Law No. 94-V "On Personal Data and Their Protection", Art. 12) | Customers, business | Must | Couriers see only their own orders; access is logged; DB in a Kazakhstan data centre |
| NFR3 | Non-functional | **Mobile-friendly** courier and customer screens (big buttons, one hand) | Courier, customer | Must | All courier actions work on a 375 px phone screen |

Total: **10 requirements** (7 functional, 3 non-functional). The prototype implements FR1–FR7 (FR7 as a proof of concept).
NFR1 is tested on a laptop; NFR2 is designed in the architecture but simplified in the prototype (role switch without login).
