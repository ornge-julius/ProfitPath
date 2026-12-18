<img width="400" height="87" alt="ProfitPath" src="./frontend/src/assets/brand/logo-lockup-dark.png#gh-dark-mode-only" />
<img width="400" height="87" alt="ProfitPath" src="./frontend/src/assets/brand/logo-lockup-light.png#gh-light-mode-only" />

# ProfitPath
This project brings together my passions for coding and trading to give me a clearer, data‑driven view of my performance and decision‑making.  It helps me analyze my trading habits and strategies so I can systematically track and refine my path to consistent profitability.
## Features

### Core Trading Features
- **Multi-Account Management**: Create, edit, delete, and switch between multiple trading accounts, with a dedicated Accounts page for comparing balances across accounts
- **Trade Management**: Add, edit, view, and delete detailed trade information with inline editing
- **Tag System**: Organize trades with custom tags, including color customization and usage tracking
- **Trade Ingest API**: `POST /api/trades` lets an agent or script upload trades as JSON (see [Trade Ingest API](#trade-ingest-api))
- **Performance Analytics**: Real-time calculation of win rate, P&L, average win/loss, profit factor, expectancy, streaks, and account balance

### Data Visualization
- **Cumulative Net Profit Chart**: Track your overall profit trajectory over time
- **Monthly Net P&L Chart**: Bar chart showing monthly profit and loss breakdown
- **Last 30 Days Net P&L Chart**: Daily P&L visualization for recent performance
- **Win/Loss Distribution Chart**: Visual breakdown of winning vs losing trades
- **Day of Week Edge Chart**: Net P&L broken down by exit day, to spot weekday patterns
- **Batch Comparison Charts**: Compare recent trades against previous performance
- **Account Comparison Chart**: Starting vs current balance across every account
- **Account Balance Trend**: Sparkline visualization of balance changes

### Views & Navigation
- **Dashboard**: At-a-glance metrics cards, a best/worst trade + streak highlights strip, key performance charts, and a recent-trades list
- **Calendar**: Monthly grid of daily P&L with weekly totals — tap a day to jump to its trades in History
- **Insights**: Deeper analytics — win rate, profit factor, expectancy, streaks, performance by tag, day-of-week edge, calls vs. puts, and batch comparison
- **Trade History**: Comprehensive trade table (with a card-based list on mobile) with sorting, filtering, and a quick-stats strip
- **Trade Detail Page**: Individual trade view with full details and inline editing
- **Tags Management**: Create, edit, and organize your trading tags in a dense, sortable list
- **Accounts**: Manage every trading account and compare their balances side by side
- **Settings**: Appearance, starting balance, and session preferences

### User Experience
- **Bottom Navigation Dock**: macOS-style dock with magnification effect, holding the five daily-workflow destinations (Dashboard, Calendar, New Trade, History, Insights)
- **Header Navigation Drawer**: houses less-frequent destinations (Tags, Accounts, Settings), account switching, theme toggle, and session controls
- **Global Date Filter**: Filter all data by date range across views
- **Global Tag Filter**: Filter trades by tags with AND/OR logic modes
- **Dark/Light Theme**: Toggle between elegant dark and warm light themes
- **Demo Mode**: Browse sample data without authentication
- **Responsive Design**: Optimized for desktop, tablet, and mobile devices, with mobile-specific layouts (e.g. card lists instead of wide tables)
- **Smooth Animations**: GSAP and Motion-powered transitions and effects

### Authentication & Security
- **Supabase Authentication**: Secure email/password sign-in
- **Protected Actions**: Edit and delete operations require authentication
- **Demo Data Access**: Unauthenticated users can view demo data in read-only mode

## Technology Stack

- **React 18+** - Modern React with hooks and functional components
- **React Router v7** - Client-side routing with nested routes
- **JavaScript (JSX)** - Pure JavaScript, no TypeScript
- **Tailwind CSS v3** - Utility-first CSS with custom design tokens
- **MUI Material** - SwipeableDrawer and other UI components
- **Recharts** - Responsive charting library
- **Lucide React** - Modern icon library
- **Supabase** - Hosted PostgreSQL database and authentication
- **FastAPI (Python)** - Trade ingest API, deployed as a Vercel Python function
- **GSAP** - Professional-grade animations
- **Motion** - React animation library (Framer Motion fork)
- **date-fns** - Modern date utility library
- **Vercel Analytics** - Performance monitoring and analytics

## Project Structure

The repo has two independent apps. Each one has its own Dockerfile, env file and Vercel project.

```
frontend/                    # React app (CRA), served by nginx in Docker
├── src/                     # App code (below)
├── Dockerfile
├── nginx.conf
└── .env                     # REACT_APP_* values (not committed)
backend/                     # FastAPI trade ingest API
├── trades.py                # The FastAPI app and POST /api/trades
├── models/                  # Pydantic request models (TradeIn, IngestRequest)
├── pyproject.toml           # Points Vercel at trades.py
├── tests/                   # pytest tests
├── requirements.txt         # Runtime dependencies
├── requirements-dev.txt     # Test dependencies
├── Dockerfile
├── .env.example             # Copy to .env
└── .env                     # SUPABASE_URL, SUPABASE_ANON_KEY (not committed)
docker-compose.yml           # Runs both apps together
```

```
frontend/src/
├── components/
│   ├── charts/              # Data visualization components
│   │   ├── AccountComparisonChart.jsx
│   │   ├── BatchComparisonLineChart.jsx
│   │   ├── CumulativeNetProfitChart.jsx
│   │   ├── DayOfWeekChart.jsx
│   │   ├── Last30DaysNetPNLChart.jsx
│   │   ├── MonthlyNetPNLChart.jsx
│   │   └── WinLossChart.jsx
│   ├── forms/               # Form components
│   │   ├── AccountEditForm.jsx
│   │   ├── SignInForm.jsx
│   │   ├── TagForm.jsx
│   │   └── TradeForm.jsx
│   ├── tables/              # Table components
│   │   └── TradeHistoryTable.jsx   # Desktop table + mobile card-list view
│   ├── ui/                  # UI components
│   │   ├── animation/       # Animation wrappers
│   │   ├── cards/           # Metric card components
│   │   │   ├── AvgWLCard.jsx
│   │   │   ├── CurrentBalanceCard.jsx
│   │   │   ├── NetProfitCard.jsx
│   │   │   └── WinRateCard.jsx
│   │   ├── AccountSelector.jsx
│   │   ├── BatchMetricsCard.jsx
│   │   ├── BottomNavDock.jsx
│   │   ├── ConfirmModal.jsx
│   │   ├── DashboardMetricsCards.jsx
│   │   ├── DemoModeBanner.jsx
│   │   ├── Dock.jsx
│   │   ├── GlobalDateFilter.jsx
│   │   ├── GlobalTagFilter.jsx
│   │   ├── Header.jsx
│   │   ├── RecentTradesList.jsx
│   │   ├── TagBadge.jsx
│   │   ├── TagPerformanceList.jsx
│   │   ├── TagSelector.jsx
│   │   └── TradeDetailView.jsx
│   └── views/               # Page-level view components
│       ├── AccountsView.jsx
│       ├── CalendarView.jsx
│       ├── DashboardView.jsx
│       ├── InsightsView.jsx
│       ├── SettingsView.jsx
│       ├── TagsManagementView.jsx
│       ├── TradeBatchComparisonView.jsx  # Embedded as a section inside Insights
│       ├── TradeDetailPage.jsx
│       └── TradeHistoryView.jsx
├── context/                 # React Context providers
│   ├── DateFilterContext.jsx
│   ├── DemoModeContext.jsx
│   ├── TagContext.jsx
│   ├── TagFilterContext.jsx
│   └── ThemeContext.jsx
├── hooks/                   # Custom React hooks
│   ├── useAppState.js
│   ├── useAuth.js
│   ├── useFilteredTrades.js
│   ├── useModalA11y.js
│   ├── useTagManagement.js
│   └── useTradeManagement.js
├── reducers/                # State management reducers
│   ├── accountsReducer.js
│   ├── tradeReducer.js
│   └── usersReducer.js
├── utils/                   # Utility functions
│   └── calculations.js
├── App.jsx                  # Main application component with routing
├── index.js                 # Application entry point
├── index.css                # Global styles and design system
└── supabaseClient.js        # Supabase client configuration
```

## Design System

ProfitPath uses a custom **Monochrome Luxe** design system featuring:

### Typography
- **Display Font**: Cormorant Garamond - Elegant serif for headings
- **Mono Font**: IBM Plex Mono - Clean monospace for data and body text

### Color Palette

#### Light Mode
- Warm cream backgrounds (#FAF8F5, #F5F2ED)
- Deep gold accents (#9E7C3C)
- Olive green for wins (#6B8E23)
- Muted red for losses (#A04050)

#### Dark Mode
- Deep charcoal backgrounds (#0A0A0B, #141416)
- Warm gold accents (#C9A962)
- Gold tones for wins
- Burgundy for losses (#8B4049)

### UI Patterns
- **Card Luxe**: Elevated cards with subtle gold border highlights on hover
- **Glass Effect**: Backdrop blur for overlays and headers
- **Noise Texture**: Subtle grain overlay for depth
- **Smooth Transitions**: Elegant cubic-bezier timing functions
- **Focus Ring**: Gold accent focus indicators

## Key Components

### State Management
- **Context Providers**: Theme, DateFilter, TagFilter, Tag, DemoMode
- **Custom Hooks**: Encapsulate business logic for trades, tags, auth, and app state
- **Reducers**: Manage complex state for accounts, trades, and users

### Navigation
- **React Router**: Nested routes with protected layouts
- **Bottom Dock**: Magnification-enabled navigation dock holding the five daily-workflow destinations (Dashboard, Calendar, New Trade, History, Insights)
- **Swipeable Drawer**: Mobile-friendly side menu with a "Navigate" section (Tags, Accounts, Settings), account switching, appearance, and session controls

### Data Flow
- **useFilteredTrades**: Combines date and tag filters
- **useTradeManagement**: CRUD operations for trades
- **useTagManagement**: CRUD operations for tags
- **useAppState**: Account management and app settings

## Getting Started

### Prerequisites
- Node.js (v14 or higher)
- npm or yarn

### Installation
1. Clone the repository
2. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```
3. Configure environment variables (see below)
4. Start the development server:
   ```bash
   npm start
   ```
5. Open [http://localhost:3000](http://localhost:3000) in your browser

### Build for Production
```bash
npm run build
```

### Docker Setup

You can run the application using Docker Compose, which simplifies the setup process.

1.  **Prerequisites**:
    - Docker and Docker Compose installed on your machine.

2.  **Environment Variables**: each app reads its own file.
    - `frontend/.env`: the `REACT_APP_*` values (see [Supabase Configuration](#supabase-configuration)). They are baked into the React build, so rebuild after changing them.
    - `backend/.env`: copy `backend/.env.example` and fill in `SUPABASE_URL` and `SUPABASE_ANON_KEY`. These are the same Supabase URL and anon key the frontend uses. Optionally set `DEFAULT_ACCOUNT_ID` to the account trades go to when a request leaves out `account_id`. Run `docker compose up -d` after changing it, because hot reload does not reread env vars.

3.  **Run with Docker**:
    - Start both apps in detached mode:
      ```bash
      docker compose up --build -d
      ```
    - Frontend: [http://localhost](http://localhost).
    - Backend: `http://localhost:8001/api/trades`, with interactive docs at `http://localhost:8001/docs`. It reloads when you save changes in `backend/`. Run `docker compose up --build` after changing `backend/requirements.txt`.

4.  **Stop the Application**:
    ```bash
    docker compose down
    ```

### Supabase Configuration

1. Create a project at [Supabase](https://supabase.com/) and note the Project URL and anon key.
2. Create a `.env` file in the `frontend/` directory with your credentials:

   ```env
   REACT_APP_SUPABASE_URL=your-supabase-url
   REACT_APP_SUPABASE_ANON_KEY=your-anon-key
   REACT_APP_DEMO_USER_ID=your-demo-user-id
   REACT_APP_DEMO_AUTH_USER_ID=your-demo-auth-user-id
   ```

3. Required database tables:
   - `trades` - Trade history records
   - `accounts` - User accounts with `starting_balance`
   - `tags` - Custom trade tags
   - `trade_tags` - Junction table for trade-tag associations

## Data Structure

### Trade Object
```javascript
{
  id: number,              // Unique identifier
  symbol: string,          // Stock symbol (e.g., "AAPL")
  position_type: 1 | 2,    // Option type (1=CALL, 2=PUT)
  entryPrice: number,      // Entry price per contract
  exitPrice: number,       // Exit price per contract
  quantity: number,        // Number of contracts
  entry_date: string,      // Entry date (YYYY-MM-DD)
  exit_date: string,       // Exit date (YYYY-MM-DD)
  profit: number,          // Calculated profit/loss
  notes: string,           // Extended notes/observations
  reasoning: string,       // Reason for entering trade
  result: 1 | 0,           // Trade outcome (1=WIN, 0=LOSS)
  option: string,          // Option contract description
  source: string,          // Trade idea source
  account_id: string,      // Associated account (UUID)
  user_id: string          // Owning Supabase user (UUID)
}
```

### Tag Object
```javascript
{
  id: number,              // Unique identifier
  name: string,            // Tag name
  color: string,           // Hex color code
  usage_count: number      // Number of associated trades
}
```

### Account Object
```javascript
{
  id: number,              // Unique identifier
  name: string,            // Account name
  starting_balance: number // Initial account balance
}
```

## Architecture Patterns

### Component Design
- **Single Responsibility**: Each component has a clear, focused purpose
- **Composition**: Complex UIs built from smaller, reusable components
- **Container/Presentational**: Views handle logic, UI components focus on rendering

### State Management
- **Context Pattern**: Global state for theme, filters, and authentication
- **Custom Hooks**: Encapsulate and reuse stateful logic
- **useMemo/useCallback**: Optimized performance for expensive calculations

### Styling
- **Tailwind CSS**: Utility-first approach with custom design tokens
- **CSS Variables**: Theme-aware colors and values
- **Responsive Design**: Mobile-first with progressive enhancement

## Performance Features

- **Memoized Calculations**: useMemo for expensive metric computations
- **Efficient Re-rendering**: Proper dependency arrays and component isolation
- **Responsive Charts**: Charts adapt to container size
- **Code Splitting**: React Router lazy loading ready
- **Vercel Speed Insights**: Real-time performance monitoring

## Routes

| Path | Component | Description |
|------|-----------|-------------|
| `/` | DashboardView | Main dashboard with metrics, highlights, and charts |
| `/history` | TradeHistoryView | Complete trade history table (mobile: card list) |
| `/detail/:tradeId` | TradeDetailPage | Individual trade details |
| `/calendar` | CalendarView | Monthly daily-P&L calendar |
| `/insights` | InsightsView | Deeper analytics, including embedded batch comparison |
| `/tags` | TagsManagementView | Tag management interface |
| `/accounts` | AccountsView | Manage and compare trading accounts |
| `/settings` | SettingsView | Appearance, starting balance, and session |
| `/comparison` | — | Redirects to `/insights` (batch comparison now lives there) |

## Trade Ingest API

`POST /api/trades` inserts trades that are already parsed into JSON. It is built for agents and scripts that read broker exports and upload the results. The route is in `backend/trades.py` and the request models are in `backend/models/`. It runs as its own service, separate from the React app (see [Deployment](#deployment)).

### Authentication

Send a Supabase user access token in the `Authorization` header. The insert runs as that user, so Supabase row-level security decides what they can write. Get a token with your email and password. The first line loads `SUPABASE_URL` and `SUPABASE_ANON_KEY` from `backend/.env` into your terminal:

```bash
set -a; source backend/.env; set +a
curl -X POST "$SUPABASE_URL/auth/v1/token?grant_type=password" \
  -H "apikey: $SUPABASE_ANON_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "..."}'
```

Use `access_token` from the response. It expires after about one hour. To get a new one, send the `refresh_token` with `grant_type=refresh_token`. Each refresh returns a new refresh token, so save it for next time.

### Request

```bash
curl -X POST https://<your-backend>/api/trades \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d @trades.json
```

```json
{
  "account_id": "<your-account-id>",
  "trades": [
    {
      "symbol": "SPY",
      "position_type": 2,
      "entry_price": 1.62,
      "exit_price": 1.85,
      "quantity": 1,
      "entry_date": "2025-09-16T00:00:00",
      "exit_date": "2025-09-16T00:00:00",
      "option": "SPY 9/17/2025 Put $658.00",
      "result": 1,
      "profit": 22.91
    }
  ]
}
```

| Field | Required | Notes |
|-------|----------|-------|
| `symbol` | yes | Ticker, for example `SPY` |
| `position_type` | yes | `1` = CALL, `2` = PUT |
| `entry_price` | yes | Price per contract |
| `quantity` | yes | Number of contracts, more than 0 |
| `entry_date` | yes | ISO 8601 date or datetime |
| `exit_price`, `exit_date` | no | Leave out for open trades |
| `profit` | no | If left out, computed as `(exit - entry) * 100 * quantity`. Send it to keep fees in the number |
| `result` | no | `1` = WIN, `0` = LOSS |
| `option`, `reasoning`, `notes` | no | Text, default `""` |
| `source` | no | Default `"API"` |

Rules:
- Only JSON is accepted. Unknown fields return `422`, so a typo fails instead of being dropped.
- `account_id` goes at the top level of the body and must be one of your accounts. It is optional when the backend has `DEFAULT_ACCOUNT_ID` set, so an agent can send only `trades`. `user_id` is the account's owner (`users.id`), looked up on the server. Do not send either on each trade.
- Send 1 to 1000 trades per request. They go in as one insert, so either all of them are saved or none are.

### Responses

| Status | Meaning |
|--------|---------|
| `201` | Saved. Body: `{"inserted": n, "ids": [...]}` |
| `400` | No `account_id` in the body and no `DEFAULT_ACCOUNT_ID` set |
| `401` | Missing, invalid, or expired token |
| `404` | `account_id` does not exist or is not yours |
| `422` | Body is not valid JSON or does not match the schema |
| `400` | Supabase refused the insert (for example, row-level security) |

### Running locally

With Docker, `docker compose up --build -d` starts the API at `http://localhost:8001/api/trades` with hot reload (see [Docker Setup](#docker-setup)). Without Docker:

```bash
cd backend
pip install -r requirements.txt uvicorn
set -a; source .env; set +a
uvicorn trades:app --reload
```

`uvicorn` is not in `requirements.txt` because Vercel does not need it.

## Deployment

Frontend and backend deploy as two Vercel projects from this one repo:

| Vercel project | Root Directory | Framework | Environment variables |
|----------------|----------------|-----------|-----------------------|
| Frontend | `frontend` | Create React App (auto-detected) | `REACT_APP_SUPABASE_URL`, `REACT_APP_SUPABASE_ANON_KEY`, `REACT_APP_DEMO_USER_ID`, `REACT_APP_DEMO_AUTH_USER_ID`, plus any other `REACT_APP_*` values |
| Backend | `backend` | FastAPI (entrypoint `trades.py`, set in `pyproject.toml`) | `SUPABASE_URL`, `SUPABASE_ANON_KEY`, optional `DEFAULT_ACCOUNT_ID` |

Neither project needs a `vercel.json`. The backend gets its own URL, for example `https://<backend-project>.vercel.app/api/trades`. The React app does not call the backend, so no CORS setup is needed.

### Setting up the backend project

1. In Vercel, choose **Add New… → Project** and import this repo again. One repo can back several projects.
2. Set **Root Directory** to `backend`. The Framework Preset should show **FastAPI**. Leave the build and output settings empty.
3. Add `SUPABASE_URL` and `SUPABASE_ANON_KEY` for Production and Preview. They are the same values as the frontend's `REACT_APP_SUPABASE_URL` and `REACT_APP_SUPABASE_ANON_KEY`.
4. Deploy. Vercel installs `backend/requirements.txt` and runs `trades.py` on Python 3.12.
5. Check it: a `POST /api/trades` with no token should return `401 {"detail":"Missing Bearer token"}`. Interactive docs are at `/docs`.

### Deployment notes

- **Preview URLs are protected by default.** Vercel Authentication sits in front of preview deployments, so a script or agent gets a Vercel login page or 401 instead of reaching FastAPI. FastAPI's own errors are JSON with a `detail` field. Send agents to the production domain, or turn off **Settings → Deployment Protection → Vercel Authentication** on the backend project.
- **Both projects build on every push.** To skip a build when its folder did not change, set **Settings → Git → Ignored Build Step** in each project to `git diff --quiet HEAD^ HEAD -- .`.
- **Env var changes need a redeploy** before they take effect.
- **Secrets stay out of git.** The root `.gitignore` ignores `.env` and `.env.*` in every folder. Only `.env.example` templates are committed. Set real values in Vercel and in your local `frontend/.env` and `backend/.env`.

## Development Notes

### Code Quality
- Consistent naming conventions (camelCase for variables, PascalCase for components)
- Proper error handling with user feedback
- Performance-optimized data transformations
- Clean component separation and prop interfaces

### Testing
- Component testing ready with React Testing Library
- Reducer testing support
- Utility function testing
- Backend tests: `cd backend && pip install -r requirements.txt -r requirements-dev.txt && pytest`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For questions or issues, please open an issue in the repository or contact the development team.

---

**Built with React and modern web technologies**
