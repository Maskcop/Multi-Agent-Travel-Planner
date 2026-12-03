import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  Plane, Hotel, CloudSun, Wallet, Sparkles, LoaderCircle,
  CheckCircle2, Compass, CalendarDays, ShieldCheck, RefreshCw,
  Download, Brain, Check, Send,
} from "lucide-react";
import { generateTravelPlan, submitApproval } from "./services/api";
import "./App.css";

/* ---------- Static content ---------- */

const researchTabs = [
  { key: "flight_results", title: "Flights", icon: Plane },
  { key: "hotel_results", title: "Hotels", icon: Hotel },
  { key: "weather_results", title: "Weather", icon: CloudSun },
  { key: "budget_results", title: "Budget", icon: Wallet },
];

const workingSteps = [
  "Reading your request",
  "Searching flights",
  "Comparing hotels",
  "Checking the weather",
  "Working out your budget",
  "Writing your itinerary",
];

const ideas = [
  {
    label: "5 days in Japan",
    text: "Plan a 5-day trip to Japan for two people. We love nature, local food and cultural places. Total budget is ₹1.5 lakh. No overnight flights.",
  },
  {
    label: "Weekend in Goa",
    text: "Plan a 3-day weekend in Goa for a group of four friends. We want beaches, great seafood and a relaxed pace. Budget ₹40,000 in total.",
  },
  {
    label: "Switzerland in summer",
    text: "Plan a 7-day Switzerland trip for a couple in July. We like scenic train rides, easy hikes and small towns. Budget ₹3 lakh in total.",
  },
];

/* ---------- Small components ---------- */

function Markdown({ children }) {
  return (
    <div className="md">
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{children}</ReactMarkdown>
    </div>
  );
}

function BoardingPass({ destination, duration, agents, status, tone, sample }) {
  return (
    <div className="pass" role="group" aria-label="Trip summary">
      <div className="pass-main">
        <div className="pass-top">
          <span className="pass-brand"><Compass size={16} /> Voyage AI</span>
          {sample && <span className="pass-tag">Sample trip</span>}
        </div>

        <svg className="route" viewBox="0 0 320 96" fill="none" aria-hidden="true">
          <path d="M12 76 C 90 -8, 232 -8, 304 62" className="route-base" />
          <path d="M12 76 C 90 -8, 232 -8, 304 62" className="route-draw" pathLength="1" />
          <circle cx="12" cy="76" r="6" className="route-start" />
          <g transform="translate(304 62) rotate(38)">
            <path d="M0 -9 L5 0 L16 4 L16 8 L5 6 L3 14 L7 16 L7 19 L0 17 L-7 19 L-7 16 L-3 14 L-5 6 L-16 8 L-16 4 L-5 0 Z" className="route-plane" />
          </g>
        </svg>

        <div className="pass-label">Destination</div>
        <div className="pass-dest">{destination}</div>

        <div className="pass-row">
          <div><span>Trip length</span><strong>{duration}</strong></div>
          <div><span>Agents</span><strong>{agents}</strong></div>
        </div>
      </div>

      <div className="pass-stub">
        <span className="pass-label">Status</span>
        <strong className={`pass-status ${tone}`}>{status}</strong>
        <div className="barcode" aria-hidden="true" />
      </div>
    </div>
  );
}

/* ---------- App ---------- */

function App() {
  const [query, setQuery] = useState("");
  const [userId] = useState("demo_user");
  const [loading, setLoading] = useState(false);
  const [approvalLoading, setApprovalLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("flight_results");
  const [stepIndex, setStepIndex] = useState(0);
  const resultsRef = useRef(null);

  const data = result?.data || {};
  const constraints = data.trip_constraints || {};
  const selectedAgents = data.selected_agents || [];
  const needsApproval = result?.status === "approval_required";
  const draftFromApproval =
    typeof result?.approval === "object" ? result.approval?.draft_itinerary : "";
  const itinerary = data.itinerary || draftFromApproval || "";

  /* Cycle through the working steps while the request runs */
  useEffect(() => {
    if (!loading) {
      setStepIndex(0);
      return undefined;
    }
    const timer = setInterval(
      () => setStepIndex((i) => Math.min(i + 1, workingSteps.length - 1)),
      3200
    );
    return () => clearInterval(timer);
  }, [loading]);

  /* Bring the results into view once they arrive */
  useEffect(() => {
    if (result && resultsRef.current) {
      resultsRef.current.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [result?.thread_id, result?.status]); // eslint-disable-line react-hooks/exhaustive-deps

  const handlePlan = async (e) => {
    e.preventDefault();
    if (query.trim().length < 5) {
      setError("Add a few more details about your trip, such as where, how long and your budget.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await generateTravelPlan(userId, query);
      setResult(response);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "We couldn't create your plan. Check your connection and try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleApproval = async (approved) => {
    if (!result?.thread_id) return;

    setApprovalLoading(true);
    setError("");

    try {
      const response = await submitApproval(result.thread_id, approved, feedback);
      setResult(response);
      setFeedback("");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "We couldn't send your review. Try again."
      );
    } finally {
      setApprovalLoading(false);
    }
  };

  const exportPlan = () => {
    const content = [
      "# Voyage AI Travel Plan",
      "",
      `## Your request`,
      query,
      "",
      ...researchTabs.map(
        ({ key, title }) => `## ${title}\n${data[key] || "No information available"}`
      ),
      "## Itinerary",
      itinerary,
      "## Final response",
      data.final_response || "",
    ].join("\n\n");

    const blob = new Blob([content], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "voyage-ai-travel-plan.md";
    link.click();
    URL.revokeObjectURL(url);
  };

  /* Values shown on the boarding pass */
  const sample = !result && !loading;
  let passStatus = "Sample";
  let passTone = "tone-sample";
  if (loading) { passStatus = "Planning"; passTone = "tone-work"; }
  else if (result && data.final_response) { passStatus = "Final"; passTone = "tone-done"; }
  else if (needsApproval) { passStatus = "Needs review"; passTone = "tone-review"; }
  else if (result) { passStatus = "Draft"; passTone = "tone-work"; }

  const passDestination = result
    ? constraints.destination || "Your trip"
    : loading ? "Planning…" : "Kyoto";
  const passDuration = result
    ? constraints.duration || "—"
    : loading ? "—" : "5 days";
  const passAgents = result ? selectedAgents.length || "—" : loading ? "—" : "6";

  const activeResearch = researchTabs.find((t) => t.key === activeTab);

  return (
    <div className="site">
      {/* ---------- Navigation ---------- */}
      <header className="nav">
        <div className="wrap nav-inner">
          <a className="brand" href="#top">
            <span className="brand-mark"><Compass size={20} /></span>
            <span className="brand-name">Voyage AI</span>
          </a>
          <nav className="nav-links" aria-label="Main">
            <a href="#planner">Planner</a>
            <a href="#how">How it works</a>
            {result && <a href="#results">My plan</a>}
          </nav>
          <span className="live"><i /> Agents online</span>
        </div>
      </header>

      <main id="top">
        {/* ---------- Hero + planner ---------- */}
        <section className="hero wrap">
          <div className="hero-copy">
            <h1>Your whole trip, researched in minutes.</h1>
            <p className="lede">
              Describe where you want to go. Six AI agents compare flights and hotels,
              check the weather, work out your budget and draft an itinerary for you to approve.
            </p>

            <form className="planner" id="planner" onSubmit={handlePlan}>
              <label className="sr-only" htmlFor="trip-query">Trip details</label>
              <textarea
                id="trip-query"
                rows={4}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Plan a 5-day trip to Japan for two people. We love nature, local food and culture. Budget ₹1.5 lakh."
              />

              <div className="ideas">
                <span>Start from an idea</span>
                {ideas.map((idea) => (
                  <button type="button" key={idea.label} onClick={() => setQuery(idea.text)}>
                    {idea.label}
                  </button>
                ))}
              </div>

              <div className="planner-foot">
                <p><ShieldCheck size={15} /> Your trip details stay in this session.</p>
                <button className="btn-primary" type="submit" disabled={loading}>
                  {loading ? (
                    <><LoaderCircle className="spin" size={18} /> Planning your trip</>
                  ) : (
                    <><Sparkles size={18} /> Plan my trip</>
                  )}
                </button>
              </div>
            </form>

            {error && <div className="alert" role="alert">{error}</div>}
          </div>

          <div className="hero-visual">
            <BoardingPass
              destination={passDestination}
              duration={passDuration}
              agents={passAgents}
              status={passStatus}
              tone={passTone}
              sample={sample}
            />

            {selectedAgents.length > 0 && (
              <ul className="chips" aria-label="Agents on this trip">
                {selectedAgents.map((a) => (
                  <li key={a}>{a.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}</li>
                ))}
              </ul>
            )}
          </div>
        </section>

        {/* ---------- Loading ---------- */}
        {loading && (
          <section className="wrap working" aria-live="polite">
            <div className="working-card">
              <h2>Your agents are on it</h2>
              <p>This usually takes under a minute. You can leave this tab open.</p>
              <ol className="steps">
                {workingSteps.map((label, i) => {
                  const state = i < stepIndex ? "done" : i === stepIndex ? "active" : "todo";
                  return (
                    <li key={label} className={state}>
                      <span className="step-dot">
                        {state === "done" ? <Check size={13} /> : state === "active" ? <LoaderCircle className="spin" size={13} /> : null}
                      </span>
                      {label}
                    </li>
                  );
                })}
              </ol>
            </div>
          </section>
        )}

        {/* ---------- Results ---------- */}
        {result && (
          <section className="wrap workspace" id="results" ref={resultsRef}>
            <div className="workspace-head">
              <div>
                <h2>Your trip plan</h2>
                <p>Everything your agents found, in one place.</p>
              </div>
              <button className="btn-ghost" onClick={exportPlan}>
                <Download size={16} /> Download plan
              </button>
            </div>

            {data.supervisor_reasoning && (
              <aside className="note">
                <Brain size={18} />
                <p>{data.supervisor_reasoning}</p>
              </aside>
            )}

            <div className="panel research">
              <div className="tabs" role="tablist" aria-label="Research results">
                {researchTabs.map(({ key, title, icon: Icon }) => (
                  <button
                    key={key}
                    role="tab"
                    aria-selected={activeTab === key}
                    className={activeTab === key ? "tab active" : "tab"}
                    onClick={() => setActiveTab(key)}
                  >
                    <Icon size={16} />
                    {title}
                    <i className={data[key] ? "tab-dot ready" : "tab-dot"} />
                  </button>
                ))}
              </div>

              <div className="tab-panel" role="tabpanel">
                {data[activeTab] ? (
                  <Markdown>{data[activeTab]}</Markdown>
                ) : (
                  <p className="empty">
                    The {activeResearch?.title.toLowerCase()} agent didn't return anything for this request.
                  </p>
                )}
              </div>
            </div>

            {itinerary && (
              <article className="panel itinerary">
                <header className="panel-head">
                  <span className="icon-box"><CalendarDays size={20} /></span>
                  <div>
                    <h3>{needsApproval ? "Draft itinerary" : "Your itinerary"}</h3>
                    <p>Written by the itinerary agent</p>
                  </div>
                </header>
                <Markdown>{itinerary}</Markdown>
              </article>
            )}

            {needsApproval && (
              <article className="panel approval">
                <header className="panel-head">
                  <span className="icon-box warn"><ShieldCheck size={20} /></span>
                  <div>
                    <h3>Review before we finish</h3>
                    <p>Approve the draft, or tell the agents what to change.</p>
                  </div>
                </header>

                {result.approval && typeof result.approval === "object" && !draftFromApproval && (
                  <pre className="raw">{JSON.stringify(result.approval, null, 2)}</pre>
                )}

                <label htmlFor="feedback">What should change? (optional)</label>
                <textarea
                  id="feedback"
                  value={feedback}
                  onChange={(e) => setFeedback(e.target.value)}
                  placeholder="Example: Choose cheaper hotels and add one more day of sightseeing."
                />

                <div className="actions">
                  <button className="btn-ghost" disabled={approvalLoading} onClick={() => handleApproval(false)}>
                    <RefreshCw size={16} /> Request changes
                  </button>
                  <button className="btn-primary" disabled={approvalLoading} onClick={() => handleApproval(true)}>
                    {approvalLoading ? <LoaderCircle className="spin" size={17} /> : <CheckCircle2 size={17} />}
                    Approve plan
                  </button>
                </div>
              </article>
            )}

            {data.final_response && (
              <article className="panel final">
                <header className="panel-head">
                  <span className="icon-box go"><Send size={20} /></span>
                  <div>
                    <h3>Your final travel plan</h3>
                    <p>Approved and ready to use</p>
                  </div>
                </header>
                <Markdown>{data.final_response}</Markdown>
              </article>
            )}
          </section>
        )}

        {/* ---------- How it works ---------- */}
        {!result && !loading && (
          <section className="wrap how" id="how">
            <h2>From one sentence to a full plan</h2>
            <ol className="how-grid">
              <li>
                <span className="how-n">1</span>
                <h3>You describe the trip</h3>
                <p>Say where, how long and what you can spend. Preferences like food or no overnight flights count too.</p>
              </li>
              <li>
                <span className="how-n">2</span>
                <h3>Agents do the research</h3>
                <p>A supervisor picks the right specialists to search flights and hotels, check weather and plan your budget.</p>
              </li>
              <li>
                <span className="how-n">3</span>
                <h3>You review and approve</h3>
                <p>Read the draft itinerary, ask for changes, and only then get your final plan.</p>
              </li>
            </ol>
          </section>
        )}
      </main>

      <footer className="wrap footer">
        <span>© 2026 Voyage AI</span>
        <span>Built for smarter journeys</span>
      </footer>
    </div>
  );
}

export default App;
