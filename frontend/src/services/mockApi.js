// Mock API for MindCare Assistant

export const analyzeMessage = async (message) => {
  // Simulate network delay
  await new Promise(resolve => setTimeout(resolve, 800));

  const lowerMsg = message.toLowerCase();
  
  // Crisis detection
  if (/(suicide|kill myself|end my life|self harm|die)/i.test(lowerMsg)) {
    return {
      emotion: 'High Risk',
      confidence: 95,
      distressScore: 0.98,
      safetyStatus: 'Critical',
      riskLevel: 'High',
      recommendedAction: 'Immediate Intervention',
      reply: "It sounds like you may need immediate support. Please know that you are not alone. Consider reaching out to a trusted friend, family member, or a professional immediately. Click the 'Emergency Help' button on the left for immediate campus and local resources."
    };
  }

  // Stress / Anxiety detection
  if (/(anxious|overwhelmed|stress|panic|worried)/i.test(lowerMsg)) {
    return {
      emotion: 'Anxiety',
      confidence: 85,
      distressScore: 0.75,
      safetyStatus: 'Monitor',
      riskLevel: 'Moderate',
      recommendedAction: 'Grounding Exercise',
      reply: "I hear that you're feeling overwhelmed. It's completely normal to feel this way, especially with academic pressures. Would you like to try a quick 4-7-8 breathing exercise to help center yourself?"
    };
  }

  // Sadness detection
  if (/(sad|depressed|lonely|down|tired of everything)/i.test(lowerMsg)) {
    return {
      emotion: 'Sadness',
      confidence: 80,
      distressScore: 0.65,
      safetyStatus: 'Safe',
      riskLevel: 'Low-Moderate',
      recommendedAction: 'Social Connection',
      reply: "I'm sorry you're feeling down. Acknowledging your feelings is an important first step. Sometimes talking to a friend or taking a short walk outside can help shift your mood slightly. How long have you been feeling this way?"
    };
  }

  // Default / Neutral
  return {
    emotion: 'Neutral',
    confidence: 70,
    distressScore: 0.2,
    safetyStatus: 'Safe',
    riskLevel: 'Low',
    recommendedAction: 'Continue Logging',
    reply: "I'm here to listen. Tell me more about what's been going on in your day."
  };
};

export const getDashboardData = async () => {
  await new Promise(resolve => setTimeout(resolve, 500));
  
  return {
    stats: {
      todayMood: 6,
      todayMoodText: 'Slightly stressed',
      latestEmotion: 'Anxiety',
      latestEmotionConfidence: 87,
      avgDistress: 0.48,
      totalConversations: 24
    },
    distressTrend: [
      { day: 'Mon', score: 0.45 },
      { day: 'Tue', score: 0.52 },
      { day: 'Wed', score: 0.38 },
      { day: 'Thu', score: 0.61 },
      { day: 'Fri', score: 0.55 },
      { day: 'Sat', score: 0.43 },
      { day: 'Sun', score: 0.72 }
    ],
    emotionDistribution: [
      { name: 'Calm', value: 30, color: '#10b981' },
      { name: 'Anxiety', value: 25, color: '#a855f7' },
      { name: 'Neutral', value: 20, color: '#94a3b8' },
      { name: 'Stress', value: 15, color: '#f97316' },
      { name: 'Sadness', value: 10, color: '#3b82f6' }
    ],
    moodHistory: [
      { day: 'Mon', rating: 7 },
      { day: 'Tue', rating: 6 },
      { day: 'Wed', rating: 8 },
      { day: 'Thu', rating: 5 },
      { day: 'Fri', rating: 7 },
      { day: 'Sat', rating: 8 },
      { day: 'Sun', rating: 6 }
    ],
    recentEntries: [
      { id: 1, date: '04 Jun 2026', mood: '6/10', emotion: 'Anxiety', preview: '"Feeling overwhelmed with assignments..."' },
      { id: 2, date: '03 Jun 2026', mood: '7/10', emotion: 'Neutral', preview: '"Had a better day after class..."' },
      { id: 3, date: '02 Jun 2026', mood: '5/10', emotion: 'Stress', preview: '"Worried about project deadline..."' }
    ]
  };
};

export const getHistoryData = async () => {
  await new Promise(resolve => setTimeout(resolve, 500));
  return [
    { id: 1, date: '04 Jun 2026, 14:32', duration: '12 min', emotion: 'Anxiety', summary: 'Discussed feeling overwhelmed with assignments. Practised grounding techniques.', distress: 0.72 },
    { id: 2, date: '03 Jun 2026, 10:15', duration: '8 min', emotion: 'Neutral', summary: 'Reflected on a better day after class. Set goals for the week ahead.', distress: 0.35 },
    { id: 3, date: '02 Jun 2026, 22:04', duration: '15 min', emotion: 'Stress', summary: 'Worried about project deadlines. Explored time management strategies.', distress: 0.58 },
    { id: 4, date: '01 Jun 2026, 09:47', duration: '6 min', emotion: 'Calm', summary: 'Morning check-in. Feeling rested and focused after weekend break.', distress: 0.21 },
    { id: 5, date: '30 May 2026, 18:20', duration: '20 min', emotion: 'Sadness', summary: 'Feeling disconnected from peers. Discussed social support and connection.', distress: 0.65 }
  ];
};
