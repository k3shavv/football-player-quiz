// ─────────────────────────────────────────────────────────────
//  FOOTBALL QUIZ — Game Logic
//
//  HOW FRONTEND ↔ BACKEND COMMUNICATION WORKS (key concept):
//
//  1. The browser loads index.html (served by Flask route "/")
//  2. JS calls fetch("/api/player") → an HTTP GET to Flask
//  3. Flask's get_player() function runs on the SERVER (Python)
//  4. Flask returns a JSON object like:
//       { name: "Messi", image: "messi.jpg", options: [...] }
//  5. JS receives the JSON, parses it, and updates the DOM.
//
//  The browser and Flask speak to each other via HTTP + JSON.
//  Flask never touches the DOM; JS never touches the database.
// ─────────────────────────────────────────────────────────────

// ── State variables ──────────────────────────────────────────
let correctAnswer = "";   // Holds the correct player name for the current round
let score = 0;            // Player's running score
let round = 1;            // Current round number
let answered = false;     // Guard: prevents clicking multiple buttons per round

// ── DOM references (grabbed once, reused throughout) ─────────
const playerImg    = document.getElementById("player-img");
const optionsGrid  = document.getElementById("options-grid");
const resultDiv    = document.getElementById("result");
const scoreEl      = document.getElementById("score");
const roundEl      = document.getElementById("round");
const buttons      = optionsGrid.querySelectorAll(".option-btn");


// ─────────────────────────────────────────────────────────────
//  loadPlayer()
//  Fetches a random player from the Flask API and updates the UI.
//  Called once on page load, then again after each round ends.
// ─────────────────────────────────────────────────────────────
async function loadPlayer() {
  answered = false;
  resultDiv.textContent = "";
  resultDiv.className = "result";

  // Disable buttons and show loading state while fetching
  buttons.forEach(btn => {
    btn.disabled = true;
    btn.textContent = "...";
    btn.className = "option-btn";
  });
  playerImg.classList.add("loading-img");

  // ── The API Call ──────────────────────────────────────────
  // fetch() sends an HTTP GET request to /api/player.
  // Flask handles it, picks a random player, and returns JSON.
  // await pauses execution here until the response arrives.
  // ─────────────────────────────────────────────────────────
  const response = await fetch("/api/player");

  // response.json() parses the raw text into a JS object.
  // After this line, `player` looks like:
  //   { name: "Messi", image: "messi.jpg", options: ["...", ...] }
  const player = await response.json();

  // ── Store the correct answer globally so checkAnswer() can use it
  correctAnswer = player.name;

  // ── Update the image ──────────────────────────────────────
  // Flask serves static files from /static/ automatically.
  // So "messi.jpg" → "/static/images/messi.jpg"
  playerImg.src = `/static/images/${player.image}`;
  playerImg.alt = "Football Player";
  playerImg.classList.remove("loading-img");

  // ── Populate the 4 option buttons ────────────────────────
  // player.options is an already-shuffled array of 4 names
  buttons.forEach((btn, i) => {
    btn.textContent = player.options[i];
    btn.disabled = false;
  });

  // Update round display
  roundEl.textContent = round;
}


// ─────────────────────────────────────────────────────────────
//  checkAnswer(clickedButton)
//  Called via onclick="checkAnswer(this)" in the HTML.
//  `this` refers to the button element that was clicked.
// ─────────────────────────────────────────────────────────────
function checkAnswer(clickedButton) {
  // Guard: if already answered this round, do nothing
  if (answered) return;
  answered = true;

  // Disable all buttons immediately to prevent extra clicks
  buttons.forEach(btn => btn.disabled = true);

  const guess = clickedButton.textContent;

  if (guess === correctAnswer) {
    // ── Correct ───────────────────────────────────────────
    clickedButton.classList.add("correct");
    resultDiv.textContent = "⚽ Correct!";
    resultDiv.classList.add("correct");
    score++;
    scoreEl.textContent = score;
  } else {
    // ── Wrong ─────────────────────────────────────────────
    clickedButton.classList.add("wrong");
    resultDiv.textContent = `❌ It was ${correctAnswer}`;
    resultDiv.classList.add("wrong");

    // Highlight the correct button in green for learning
    buttons.forEach(btn => {
      if (btn.textContent === correctAnswer) {
        btn.classList.add("correct");
      }
    });
  }

  // ── Auto-advance to the next player after 1.5 seconds ───
  // setTimeout schedules loadPlayer() to run after the delay.
  // This gives the user time to see the feedback.
  round++;
  setTimeout(loadPlayer, 1500);
}


// ─────────────────────────────────────────────────────────────
//  Kick off the game when the page first loads
// ─────────────────────────────────────────────────────────────
loadPlayer();
