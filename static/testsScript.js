// Quiz state
let currentQuestion = 0;
let userAnswers = Array(questions.length).fill(null);
let flaggedQuestions = [];
let startTime = new Date();
let timerInterval;
let quizSubmitted = false;
let timeAllowed = 7200; // 3 hours in seconds

// DOM elements
const questionNumberEl = document.getElementById('questionNumber');
const questionTextEl = document.getElementById('questionText');
const questionEndEl = document.getElementById('questionEnd');
const optionsContainerEl = document.getElementById('optionsContainer');
const prevButton = document.getElementById('prevButton');
const nextButton = document.getElementById('nextButton');
const submitButton = document.getElementById('submitButton');
const progressBarEl = document.getElementById('progressBar');
const answeredCountEl = document.getElementById('answeredCount');
const totalQuestionsEl = document.getElementById('totalQuestions');
const timeDisplayEl = document.getElementById('timeDisplay');
const navButtonsEl = document.getElementById('navButtons');
const flagButton = document.getElementById('flagButton');
const timerEl = document.getElementById('timer');
const quizContainerEl = document.getElementById('quizContainer');
const resultsContainerEl = document.getElementById('resultsContainer');
const resultsSummaryEl = document.getElementById('resultsSummary');
const resultsDetailsEl = document.getElementById('resultsDetails');
const sidebarEl = document.getElementById('sidebar');

// Initialize quiz
function initQuiz() {
    totalQuestionsEl.textContent = questions.length;
    
    // Create navigation buttons
    for (let i = 0; i < questions.length; i++) {
        const button = document.createElement('div');
        button.className = 'nav-button';
        button.textContent = i + 1;
        button.addEventListener('click', () => navigateToQuestion(i));
        navButtonsEl.appendChild(button);
    }
    
    // Start timer
    startTimer();
    
    // Load first question
    loadQuestion(currentQuestion);
}

// Load question
function loadQuestion(index) {
    // Update current question indicator
    document.querySelectorAll('.nav-button').forEach((btn, i) => {
        btn.classList.toggle('current', i === index);
        btn.classList.toggle('flagged', flaggedQuestions.includes(i));
    });
    
    const question = questions[index];
    questionNumberEl.textContent = `Question ${index + 1}`;
    questionTextEl.textContent = question.question;
    questionEndEl.textContent = question.questionEnd;
    optionsContainerEl.innerHTML = '';
    
    // --- NEW IMAGE HANDLING CODE ---
    if (question.image && questionImageEl) {
        questionImageEl.src = question.image;
        questionImageEl.style.display = 'block';
    } else if (questionImageEl) {
        questionImageEl.src = '';
        questionImageEl.style.display = 'none';
    }
    // --------------------------------
    
    // Add new options
    question.options.forEach((option, i) => {
        const optionEl = document.createElement('div');
        optionEl.className = 'option';
        if (userAnswers[index] === i) {
            optionEl.classList.add('selected');
        }
        
        const radio = document.createElement('input');
        radio.type = 'radio';
        radio.name = 'option';
        radio.id = `option-${i}`;
        radio.value = i;
        radio.checked = userAnswers[index] === i;
        radio.disabled = quizSubmitted;
        radio.addEventListener('change', () => selectOption(i));
        
        const label = document.createElement('label');
        label.htmlFor = `option-${i}`;
        label.textContent = option;
        
        optionEl.appendChild(radio);
        optionEl.appendChild(label);
        optionsContainerEl.appendChild(optionEl);
    });
    
    // Update flag button
    flagButton.textContent = flaggedQuestions.includes(index) ? 'Unflag Question' : 'Flag Question';
    flagButton.disabled = quizSubmitted;
    
    // Update navigation buttons
    updateNavigation();
}

// Select option
function selectOption(optionIndex) {
    userAnswers[currentQuestion] = optionIndex;
    
    // Update selected style
    document.querySelectorAll('.option').forEach((opt, i) => {
        opt.classList.toggle('selected', i === optionIndex);
    });
    
    // Update answered count
    updateAnsweredCount();
    
    // Update navigation buttons
    document.querySelectorAll('.nav-button')[currentQuestion].classList.add('answered');
}

// Navigate to question
function navigateToQuestion(index) {
    if (quizSubmitted) return;
    
    currentQuestion = index;
    loadQuestion(currentQuestion);
}

// Update navigation buttons
function updateNavigation() {
    prevButton.disabled = currentQuestion === 0 || quizSubmitted;
    nextButton.disabled = currentQuestion === questions.length - 1 || quizSubmitted;
    
    // Update progress bar
    const progress = ((currentQuestion + 1) / questions.length) * 100;
    progressBarEl.style.width = `${progress}%`;
}

// Update answered count
function updateAnsweredCount() {
    const answered = userAnswers.filter(answer => answer !== null).length;
    answeredCountEl.textContent = answered;
}

// Flag question
function toggleFlag() {
    if (quizSubmitted) return;
    
    const index = flaggedQuestions.indexOf(currentQuestion);
    if (index === -1) {
        flaggedQuestions.push(currentQuestion);
        flagButton.textContent = 'Unflag Question';
    } else {
        flaggedQuestions.splice(index, 1);
        flagButton.textContent = 'Flag Question';
    }
    
    // Update navigation button
    document.querySelectorAll('.nav-button')[currentQuestion].classList.toggle('flagged', flaggedQuestions.includes(currentQuestion));
}

// Start timer
function startTimer() {
    updateTimer();
    timerInterval = setInterval(updateTimer, 1000);
}

function updateTimer() {
    const now = new Date();
    const elapsed = Math.floor((now - startTime) / 1000);
    const minutes = Math.floor(elapsed / 60);
    const seconds = elapsed % 60;
    const timeString = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    timerEl.textContent = `Time: ${timeString}`;
    timeDisplayEl.textContent = timeString;

    if (elapsed >= timeAllowed) {
        alert("Time's up! Your work is being auto-submitted now.");
        submitQuiz();
    }
}

// Submit quiz
function submitQuiz() {
    if (confirm("Are you sure you want to submit your answers? You won't be able to make changes after submitting.")) {
        quizSubmitted = true;
        clearInterval(timerInterval);
        navButtonsEl.style.display = 'none';
        submitButton.style.display = 'none';
        sidebarEl.style.display = 'none';
        
        // Calculate score
        let score = 0;
        userAnswers.forEach((answer, index) => {
            if (answer !== null && questions[index].options[answer] === questions[index].answer) {
                score++;
            }
        });
        
        // Show results
        showResults(score);
    }
}

// Show results
function showResults(score) {
// Hide quiz container
quizContainerEl.style.display = 'none';

// Show results container
resultsContainerEl.style.display = 'block';

const totalQuestions = questions.length;

// Calculate percentage and rounded score out of 100
const percentage = Math.round((score / totalQuestions) * 100);

resultsSummaryEl.innerHTML = `
    You got <strong style="color: red;">${score} out of ${totalQuestions}</strong> correct (${percentage}%)<br>
    Score: <strong style="color: red;">${percentage}/100</strong><br>
`;

// Build detailed results
let resultsHTML = '<h3>Question Review:</h3>';

questions.forEach((question, index) => {
    const userAnswerIndex = userAnswers[index];
    const userAnswer = userAnswerIndex !== null ? question.options[userAnswerIndex] : "Not answered";
    const isCorrect = userAnswer === question.answer;

    resultsHTML += `
        <div class="question-review" style="margin-bottom: 20px; padding: 15px; border: 1px solid #ddd; border-radius: 5px;">
            <div style="font-weight: bold;">Question ${index + 1}:</div>
            <div style="margin: 10px 0;">${question.question}</div>
            <div style="margin: 5px 0;"><strong>Your answer:</strong> <span style="color: ${isCorrect ? 'green' : 'red'}">${userAnswer}</span></div>
            <div style="margin: 5px 0;"><strong>Correct answer:</strong> ${question.answer}</div>
            <div style="margin: 5px 0;"><strong>Explanation:</strong> ${question.explanation}</div>
        </div>
    `;
});

resultsDetailsEl.innerHTML = resultsHTML;
}


// Event listeners
prevButton.addEventListener('click', () => {
    if (currentQuestion > 0) {
        currentQuestion--;
        loadQuestion(currentQuestion);
    }
});

nextButton.addEventListener('click', () => {
    if (currentQuestion < questions.length - 1) {
        currentQuestion++;
        loadQuestion(currentQuestion);
    }
});

submitButton.addEventListener('click', submitQuiz);
flagButton.addEventListener('click', toggleFlag);

// Initialize the quiz
initQuiz();