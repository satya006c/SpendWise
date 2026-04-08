function Help() {
  const faqs = [
    {
      question: "How do I add a transaction?",
      answer: "Go to the Transactions page and enter your income or expense details.",
    },
    {
      question: "How does forecasting work?",
      answer: "SpendWise uses your transaction history to predict future spending trends.",
    },
    {
      question: "Can I set a monthly budget?",
      answer: "Yes! You can configure your budget in the Settings page.",
    },
    {
      question: "Why are my reports empty?",
      answer: "Reports need transaction history to generate insights and recommendations.",
    },
  ];

  const guides = [
    {
      icon: "💰",
      title: "Track Spending",
      desc: "Record every expense and income to understand your financial behavior.",
    },
    {
      icon: "📊",
      title: "View Analytics",
      desc: "Analyze category spending, yearly trends, and top expenses.",
    },
    {
      icon: "📈",
      title: "Get Forecasts",
      desc: "See future spending predictions and AI-powered financial suggestions.",
    },
    {
      icon: "🎯",
      title: "Set Goals",
      desc: "Use budgets and recommendations to improve your money habits.",
    },
  ];

  return (
    <div className="page help-page">
      <div className="help-header">
        <h1>❓ Help & Support</h1>
        <p>Everything you need to know about using SpendWise effectively.</p>
      </div>

      {/* Quick Guide */}
      <div className="help-section">
        <h2>🚀 Quick Start Guide</h2>
        <div className="help-guide-grid">
          {guides.map((guide, index) => (
            <div className="help-card" key={index}>
              <div className="help-icon">{guide.icon}</div>
              <h3>{guide.title}</h3>
              <p>{guide.desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* FAQ */}
      <div className="help-section">
        <h2>📌 Frequently Asked Questions</h2>
        <div className="faq-list">
          {faqs.map((faq, index) => (
            <div className="faq-card" key={index}>
              <h3>{faq.question}</h3>
              <p>{faq.answer}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Support */}
      <div className="help-section">
        <h2>📞 Need More Help?</h2>
        <div className="support-box">
          <p>
            If you need further assistance, contact the SpendWise support team
            or check your project documentation.
          </p>
          <button>📩 Contact Support</button>
        </div>
      </div>
    </div>
  );
}

export default Help;