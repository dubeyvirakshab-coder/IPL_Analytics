# 🏏 IPL Cricket Data Analytics

An end-to-end IPL Cricket Data Analytics project that explores historical Indian Premier League data from 2008 to 2025 using Python, MySQL, Flask and interactive web visualizations.

The project analyzes match results, team performance, player statistics, batting and bowling trends, toss impact, venues and innings performance through an interactive analytics dashboard.

---

## 📌 Project Overview

The Indian Premier League generates a large amount of cricket data every season. This project transforms historical IPL match and ball-by-ball data into meaningful insights using data analytics and visualization techniques.

It combines Python-based exploratory data analysis, MySQL database management and a Flask-powered interactive dashboard.

**Dataset Coverage:** 2008–2025

**Dataset Size:**
- 1,169 IPL matches
- 278,205 ball-by-ball delivery records
- 18 seasons
- 15 participating teams

---

## 🎯 Project Objectives

- Analyze historical IPL match data.
- Identify the most successful IPL teams.
- Evaluate player batting and bowling performances.
- Compare first-innings and second-innings scoring patterns.
- Analyze toss decisions and their impact on match results.
- Compare chasing and defending strategies.
- Study stadium-wise match distribution and scoring patterns.
- Build an interactive web-based analytics dashboard.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| MySQL | Relational database management |
| Flask | Backend and API development |
| HTML5 | Dashboard structure |
| CSS3 | Dashboard styling |
| JavaScript | Interactive functionality |
| Chart.js | Interactive charts |

---

## 📂 Project Structure

```text
IPL_Analytics/
│
├── Dataset/
│   ├── raw/
│   └── processed/
│       ├── matches.csv
│       └── deliveries.csv
│
├── Python/
│   ├── season_analysis.py
│   ├── team_analysis.py
│   ├── batting_analysis.py
│   ├── bowling_analysis.py
│   ├── player_analysis.py
│   ├── toss_analysis.py
│   ├── chasing_analysis.py
│   ├── venue_analysis.py
│   ├── phase_analysis.py
│   ├── match_results_analysis.py
│   └── mysql_import.py
│
├── SQL/
│   └── ipl_analysis.sql
│
├── Dashboard/
│   ├── app.py
│   ├── config.py
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       ├── css/
│       │   └── style.css
│       ├── js/
│       │   └── dashboard.js
│       └── images/
│
├── Reports/
│
├── requirements.txt
└── README.md
```

---

## 📊 Data Analysis Modules

### 1. Season Analysis
- Total matches played per season.
- Season-wise match distribution.
- Historical IPL season trends.

### 2. Team Analysis
- Total matches and wins by franchise.
- Team performance comparison.
- Historical franchise name normalization.

### 3. Batting Analysis
- Total runs scored by players.
- Batting average.
- Strike rate.
- Fours and sixes.
- Player batting rankings.

### 4. Bowling Analysis
- Total wickets taken.
- Bowling economy.
- Bowling average.
- Bowler performance rankings.

### 5. Player Analysis
- Top run scorers.
- Leading wicket takers.
- Individual player performance.

### 6. Toss Analysis
- Toss-winning teams.
- Batting and fielding decisions.
- Toss winner match win percentage.

### 7. Chasing Analysis
- Matches won while batting first.
- Matches won while batting second.
- Chasing versus defending comparison.

### 8. Venue Analysis
- Most frequently hosted IPL venues.
- Venue-wise match distribution.
- Average first-innings scores.
- Stadium scoring patterns.

### 9. Phase Analysis
- Powerplay overs.
- Middle overs.
- Death overs.
- Runs, wickets and run rates by phase.

### 10. Match Results Analysis
- Team-wise match victories.
- Wins by runs.
- Wins by wickets.
- Tied matches and no-result matches.

---

## 🖥️ Interactive Dashboard

The project includes a web-based dashboard developed using Flask, HTML, CSS, JavaScript and Chart.js.

### Dashboard Sections

**1. Overview**
- Total matches.
- Total deliveries.
- Total seasons.
- Total teams.
- Matches per season.
- Team performance.
- Runs distribution.
- Wicket distribution.
- Toss impact.
- Chasing versus defending.

**2. Players**
- Top run scorers.
- Top wicket takers.
- Batting leaderboard.
- Bowling leaderboard.
- Player search.

**3. Teams**
- Team wins comparison.
- Win percentage.
- Franchise performance table.

**4. Match Analysis**
- Match victory types.
- Chasing versus defending.
- Phase-wise runs.
- Phase-wise wickets.
- Run rate by match phase.

**5. Venues**
- Total venues.
- Most hosted stadiums.
- Average first-innings scores.
- Venue-wise match statistics.

---

## 🗄️ Database

**Database Name:** `ipl_analytics`

The project uses MySQL to store and retrieve IPL match and ball-by-ball delivery records.

### Main Tables

**matches**
- Match identification.
- Season and date.
- Participating teams.
- Venue and city.
- Toss information.
- Match winner and result.

**deliveries**
- Match identification.
- Innings and ball information.
- Batting and bowling teams.
- Striker and bowler.
- Runs and extras.
- Wicket and dismissal information.

The `deliveries` table references the `matches` table through `match_id`.

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/IPL_Analytics.git
```

```bash
cd IPL_Analytics
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate it on macOS or Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

- Install and start MySQL.
- Create a database named `ipl_analytics`.
- Execute the SQL script in `SQL/ipl_analysis.sql`.
- Configure your local database credentials in the application configuration.

### 5. Prepare the Dataset

Place the source dataset in `Dataset/raw/` and generate the processed CSV files using the Python preprocessing workflow.

The processed datasets are:

- `matches.csv`
- `deliveries.csv`

### 6. Import Data into MySQL

Run:

```bash
python Python/mysql_import.py
```

**Important:** The import script replaces existing table data before importing. Run it only when you intend to reload the dataset.

### 7. Start the Flask Dashboard

```bash
python Dashboard/app.py
```

### 8. Open the Dashboard

Visit:

```text
http://127.0.0.1:5000/
```

---

## 📈 Key Analytical Findings

Some findings from the historical dataset:

- Virat Kohli is the leading run scorer in the analyzed dataset.
- Yuzvendra Chahal is the leading wicket taker.
- Mumbai Indians have the highest recorded team win count.
- Wankhede Stadium is among the most frequently used IPL venues.
- Death overs have a higher scoring run rate than the powerplay and middle overs in the analyzed delivery data.

These findings are based on the current dataset and its preprocessing and analytical definitions.

---

## 📷 Dashboard Screenshots

Screenshots of the completed dashboard will be added here.

Suggested screenshots:

- Dashboard Overview
- Player Analytics
- Team Analytics
- Match Analysis
- Venue Analytics

---

## 📚 Dataset Source

The project uses the IPL Men's CSV2 ball-by-ball dataset from **Cricsheet**.

Website: https://cricsheet.org/

Dataset coverage in this project: 2008–2025.

---

## 🔮 Future Enhancements

- Global season and team filters.
- Advanced player comparison.
- Individual player profiles.
- More interactive visualizations.
- PDF analytical report generation.
- Advanced statistical analysis.
- Improved dashboard responsiveness.

---

## 👨‍💻 Author

**IPL Cricket Data Analytics Project**

Developed as an end-to-end Data Analytics portfolio project using Python, MySQL and Flask.

---

## ⭐ Acknowledgements

Thanks to Cricsheet for providing cricket data for analysis and learning.

If you find this project useful, consider giving the repository a star on GitHub.