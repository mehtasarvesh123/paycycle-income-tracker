<div align="center">
  <h1>PayCycle — Income &amp; Payout Tracker</h1>
  <p>
    A web application built with <strong>Python, Flask, and MySQL</strong> for logging payouts, calculating monthly income totals, and tracking month-over-month changes with exact financial precision.
  </p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
    <img src="https://img.shields.io/badge/MySQL-8.0+-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL" />
    <img src="https://img.shields.io/badge/Render-Deployed-46E3B7?style=for-the-badge&logo=render&logoColor=black" alt="Render" />
  </p>
</div>

<hr />

<h2>Features</h2>
<ul>
  <li><strong>Payout Logging:</strong> Record income entries with strict <code>DATE</code> validation and positive-amount enforcement.</li>
  <li><strong>Exact Financial Precision:</strong> Uses MySQL <code>DECIMAL(12, 2)</code> and InnoDB transactions to avoid floating-point rounding errors.</li>
  <li><strong>Monthly Rollups:</strong> Aggregates payouts by month (<code>month_key</code>) into summary records to track total income and month-over-month trends.</li>
  <li><strong>Automated Database Testing:</strong> Includes a dedicated test database (<code>paycycle_test</code>) and test suite (<code>test_db.py</code>) covering valid inserts, constraint checks, and rollup calculations.</li>
</ul>

<h2>Tech Stack</h2>
<table>
  <thead>
    <tr>
      <th>Layer</th>
      <th>Technology</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Backend</strong></td>
      <td>Python, Flask</td>
    </tr>
    <tr>
      <td><strong>Database</strong></td>
      <td>MySQL 8.0+ (<code>mysql-connector-python</code>, InnoDB)</td>
    </tr>
    <tr>
      <td><strong>Configuration</strong></td>
      <td><code>python-dotenv</code> (<code>.env</code>)</td>
    </tr>
    <tr>
      <td><strong>Deployment</strong></td>
      <td>Render</td>
    </tr>
  </tbody>
</table>

<h2>Project Structure</h2>
<pre><code>paycycle-income-tracker/
├── app.py              # Flask application entry point and routes
├── database.py         # MySQL connection helper and query functions
├── test_db.py          # Automated database and rollup test suite
├── requirements.txt    # Python dependencies
├── .env                # Local environment variables (gitignored)
└── .gitignore</code></pre>

<h2>Database Schema</h2>
<p>The application uses two primary tables in MySQL:</p>
<ul>
  <li><strong><code>payments</code>:</strong> Stores individual payout records with <code>DECIMAL(12, 2)</code> amounts, <code>DATE</code> fields, and a <code>CHECK</code> constraint ensuring positive amounts.</li>
  <li><strong><code>monthly_summaries</code>:</strong> Stores aggregated monthly totals grouped by <code>month_key</code> for tracking month-over-month income changes.</li>
</ul>

<h2>Local Setup</h2>

<h3>1. Clone the repository</h3>
<pre><code>git clone https://github.com/mehtasarvesh123/paycycle-income-tracker.git
cd paycycle-income-tracker</code></pre>

<h3>2. Create and activate a virtual environment</h3>
<pre><code>python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# macOS / Linux
source venv/bin/activate</code></pre>

<h3>3. Install dependencies</h3>
<pre><code>pip install -r requirements.txt</code></pre>

<h3>4. Configure environment variables</h3>
<p>Create a <code>.env</code> file in the root directory:</p>
<pre><code>DB_HOST=localhost
DB_PORT=3306
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=paycycle_app
TEST_DB_NAME=paycycle_test</code></pre>

<h3>5. Set up the MySQL databases</h3>
<p>
  Create the application and test databases in MySQL (<code>paycycle_app</code> and <code>paycycle_test</code>) and run your schema initialization script to create the <code>payments</code> and <code>monthly_summaries</code> tables.
</p>

<h3>6. Run the application</h3>
<pre><code>python app.py</code></pre>

<h2>Running Tests</h2>
<p>To verify database connectivity, constraints, and monthly rollup logic:</p>
<pre><code>python test_db.py</code></pre>

<h2>Deployment</h2>
<p>This project is structured for deployment on <strong>Render</strong>:</p>
<ol>
  <li>Connect your GitHub repository to a new Render Web Service.</li>
  <li>Add your production MySQL credentials as environment variables in the Render dashboard.</li>
  <li>Set the start command (e.g., <code>gunicorn app:app</code>).</li>
</ol>

<h2>License</h2>
<p>This project is open source and available under the <a href="LICENSE">MIT License</a>.</p>
