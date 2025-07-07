import React, { useState, useEffect, useContext, createContext } from 'react';
import axios from 'axios';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchUserProfile();
    } else {
      setLoading(false);
    }
  }, []);

  const fetchUserProfile = async () => {
    try {
      const response = await axios.get(`${API}/auth/me`);
      setUser(response.data);
    } catch (error) {
      console.error('Failed to fetch user profile:', error);
      localStorage.removeItem('token');
      delete axios.defaults.headers.common['Authorization'];
    } finally {
      setLoading(false);
    }
  };

  const login = async (username, password) => {
    try {
      const response = await axios.post(`${API}/auth/login`, { username, password });
      const { access_token, user: userData } = response.data;
      
      localStorage.setItem('token', access_token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
      setUser(userData);
      
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Login failed' };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    delete axios.defaults.headers.common['Authorization'];
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Quiz Timer Component
const QuizTimer = ({ duration, onTimeUp }) => {
  const [timeLeft, setTimeLeft] = useState(duration);

  useEffect(() => {
    if (timeLeft <= 0) {
      onTimeUp();
      return;
    }

    const timer = setInterval(() => {
      setTimeLeft(prev => prev - 1);
    }, 1000);

    return () => clearInterval(timer);
  }, [timeLeft, onTimeUp]);

  const formatTime = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className={`timer ${timeLeft <= 300 ? 'timer-warning' : ''}`}>
      <div className="timer-display">
        Time Remaining: {formatTime(timeLeft)}
      </div>
      <div className="timer-bar">
        <div 
          className="timer-fill" 
          style={{ width: `${(timeLeft / duration) * 100}%` }}
        ></div>
      </div>
    </div>
  );
};

// Question Palette Component
const QuestionPalette = ({ questions, answers, currentQuestion, onQuestionSelect }) => {
  return (
    <div className="question-palette">
      <h3>Questions</h3>
      <div className="palette-grid">
        {questions.map((question, index) => (
          <button
            key={question.id}
            className={`palette-btn ${
              answers[question.id] ? 'answered' : 'unanswered'
            } ${currentQuestion === index ? 'current' : ''}`}
            onClick={() => onQuestionSelect(index)}
          >
            {index + 1}
          </button>
        ))}
      </div>
    </div>
  );
};

// Quiz Interface Component
const QuizInterface = ({ quiz, onSubmit }) => {
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [timeLeft, setTimeLeft] = useState(quiz.duration_minutes * 60);

  const currentQuestion = quiz.questions[currentQuestionIndex];

  const handleAnswerSelect = (questionId, optionId) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: optionId
    }));
  };

  const handlePrevious = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1);
    }
  };

  const handleNext = () => {
    if (currentQuestionIndex < quiz.questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    }
  };

  const handleSubmit = () => {
    if (window.confirm('Are you sure you want to submit your quiz?')) {
      onSubmit(answers);
    }
  };

  const handleTimeUp = () => {
    alert('Time is up! Your quiz will be submitted automatically.');
    onSubmit(answers);
  };

  return (
    <div className="quiz-interface">
      <div className="quiz-header">
        <h2>{quiz.title}</h2>
        <QuizTimer duration={timeLeft} onTimeUp={handleTimeUp} />
      </div>
      
      <div className="quiz-content">
        <div className="quiz-main">
          <div className="question-section">
            <div className="question-header">
              <h3>Question {currentQuestionIndex + 1} of {quiz.questions.length}</h3>
              <div className="question-points">Points: {currentQuestion.points}</div>
            </div>
            
            <div className="question-content">
              <div 
                className="question-text"
                dangerouslySetInnerHTML={{ __html: currentQuestion.question_text }}
              />
              {currentQuestion.question_image_url && (
                <img 
                  src={currentQuestion.question_image_url} 
                  alt="Question" 
                  className="question-image"
                />
              )}
            </div>

            <div className="options-section">
              {currentQuestion.options.map((option, index) => (
                <div key={option.id} className="option-item">
                  <label className="option-label">
                    <input
                      type="radio"
                      name={`question-${currentQuestion.id}`}
                      value={option.id}
                      checked={answers[currentQuestion.id] === option.id}
                      onChange={() => handleAnswerSelect(currentQuestion.id, option.id)}
                    />
                    <span className="option-letter">{String.fromCharCode(65 + index)}</span>
                    <div className="option-content">
                      <div 
                        className="option-text"
                        dangerouslySetInnerHTML={{ __html: option.text }}
                      />
                      {option.image_url && (
                        <img 
                          src={option.image_url} 
                          alt={`Option ${String.fromCharCode(65 + index)}`} 
                          className="option-image"
                        />
                      )}
                    </div>
                  </label>
                </div>
              ))}
            </div>
          </div>

          <div className="quiz-navigation">
            <button 
              className="nav-btn previous-btn"
              onClick={handlePrevious}
              disabled={currentQuestionIndex === 0}
            >
              Previous
            </button>
            
            <button 
              className="nav-btn next-btn"
              onClick={handleNext}
              disabled={currentQuestionIndex === quiz.questions.length - 1}
            >
              Next
            </button>
            
            <button 
              className="nav-btn submit-btn"
              onClick={handleSubmit}
            >
              Submit Quiz
            </button>
          </div>
        </div>

        <div className="quiz-sidebar">
          <QuestionPalette 
            questions={quiz.questions}
            answers={answers}
            currentQuestion={currentQuestionIndex}
            onQuestionSelect={setCurrentQuestionIndex}
          />
        </div>
      </div>
    </div>
  );
};

// Quiz List Component
const QuizList = ({ onStartQuiz }) => {
  const [quizzes, setQuizzes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchQuizzes();
  }, []);

  const fetchQuizzes = async () => {
    try {
      const response = await axios.get(`${API}/quizzes`);
      setQuizzes(response.data);
    } catch (error) {
      console.error('Failed to fetch quizzes:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading quizzes...</div>;
  }

  return (
    <div className="quiz-list">
      <h2>Available Quizzes</h2>
      {quizzes.length === 0 ? (
        <div className="no-quizzes">No quizzes available at the moment.</div>
      ) : (
        <div className="quiz-grid">
          {quizzes.map(quiz => (
            <div key={quiz.id} className="quiz-card">
              <h3>{quiz.title}</h3>
              <p className="quiz-description">{quiz.description}</p>
              <div className="quiz-details">
                <span className="quiz-subject">Subject: {quiz.subject}</span>
                <span className="quiz-duration">Duration: {quiz.duration_minutes} minutes</span>
                <span className="quiz-questions">Questions: {quiz.questions.length}</span>
              </div>
              <button 
                className="start-quiz-btn"
                onClick={() => onStartQuiz(quiz)}
              >
                Start Quiz
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

// Quiz Results Component
const QuizResults = ({ result, onBackToQuizzes }) => {
  return (
    <div className="quiz-results">
      <div className="results-header">
        <h2>Quiz Results</h2>
      </div>
      
      <div className="results-content">
        <div className="score-display">
          <div className="score-circle">
            <span className="score-value">{result.score.toFixed(1)}%</span>
          </div>
          <div className="score-details">
            <p>Correct Answers: {result.correct_answers} / {result.total_questions}</p>
            <p className={`score-grade ${result.score >= 70 ? 'pass' : 'fail'}`}>
              {result.score >= 70 ? 'Passed' : 'Failed'}
            </p>
          </div>
        </div>
        
        <div className="results-actions">
          <button className="back-btn" onClick={onBackToQuizzes}>
            Back to Quizzes
          </button>
        </div>
      </div>
    </div>
  );
};

// Login Component
const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    const result = await login(username, password);
    
    if (!result.success) {
      setError(result.error);
    }
    
    setLoading(false);
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <h1>Advanced Quiz App</h1>
          <p>Welcome to the ultimate quiz experience</p>
        </div>
        
        <form onSubmit={handleSubmit} className="login-form">
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              placeholder="Enter your username"
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              placeholder="Enter your password"
            />
          </div>
          
          {error && <div className="error-message">{error}</div>}
          
          <button type="submit" disabled={loading} className="login-btn">
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>
        
        <div className="login-footer">
          <p>Demo Credentials:</p>
          <p><strong>Admin:</strong> admin / admin123</p>
          <p><small>Contact your administrator for student credentials</small></p>
        </div>
      </div>
    </div>
  );
};

// Main App Component
const App = () => {
  const { user, logout, loading } = useAuth();
  const [currentView, setCurrentView] = useState('quizzes');
  const [currentQuiz, setCurrentQuiz] = useState(null);
  const [quizResults, setQuizResults] = useState(null);

  const handleStartQuiz = async (quiz) => {
    try {
      // Start the quiz attempt
      await axios.post(`${API}/quizzes/${quiz.id}/start`);
      setCurrentQuiz(quiz);
      setCurrentView('quiz');
    } catch (error) {
      alert('Failed to start quiz: ' + (error.response?.data?.detail || 'Unknown error'));
    }
  };

  const handleQuizSubmit = async (answers) => {
    try {
      const response = await axios.post(`${API}/quizzes/${currentQuiz.id}/submit`, {
        quiz_id: currentQuiz.id,
        answers
      });
      
      setQuizResults(response.data);
      setCurrentView('results');
    } catch (error) {
      alert('Failed to submit quiz: ' + (error.response?.data?.detail || 'Unknown error'));
    }
  };

  const handleBackToQuizzes = () => {
    setCurrentView('quizzes');
    setCurrentQuiz(null);
    setQuizResults(null);
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  if (!user) {
    return <Login />;
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <h1>Advanced Quiz App</h1>
          <div className="header-actions">
            <span className="user-info">
              Welcome, {user.username} ({user.role})
            </span>
            <button onClick={logout} className="logout-btn">
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="app-main">
        {currentView === 'quizzes' && (
          <QuizList onStartQuiz={handleStartQuiz} />
        )}
        
        {currentView === 'quiz' && currentQuiz && (
          <QuizInterface 
            quiz={currentQuiz} 
            onSubmit={handleQuizSubmit}
          />
        )}
        
        {currentView === 'results' && quizResults && (
          <QuizResults 
            result={quizResults} 
            onBackToQuizzes={handleBackToQuizzes}
          />
        )}
      </main>
    </div>
  );
};

// App with Auth Provider
const AppWithAuth = () => {
  return (
    <AuthProvider>
      <App />
    </AuthProvider>
  );
};

export default AppWithAuth;