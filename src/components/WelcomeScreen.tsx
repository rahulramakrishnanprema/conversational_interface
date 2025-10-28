import { FileText, BarChart3, CheckCircle } from 'lucide-react';

const suggestions = [
  {
    icon: FileText,
    title: 'Query Project Artefacts',
    description: 'Access and explore project documents and artefacts',
  },
  {
    icon: BarChart3,
    title: 'Metrics Insight',
    description: 'Get insights and analysis on project metrics',
  },
  {
    icon: CheckCircle,
    title: 'Project Status',
    description: 'Check current project status and progress',
  },
];

interface WelcomeScreenProps {
  onSuggestionClick: (text: string) => void;
}

export default function WelcomeScreen({ onSuggestionClick }: WelcomeScreenProps) {
  return (
    <div className="flex-1 flex items-center justify-center p-8">
      <div className="max-w-3xl w-full">
        <div className="text-center mb-12">
          <img
            src="/Aristotlei-logo.png"
            alt="Aristotle-I Logo"
            className="h-24 w-24 mx-auto mb-6 object-contain"
          />
          <h1 className="text-4xl font-bold text-gray-800 mb-3">
            Welcome to Aristotle-I
          </h1>
          <p className="text-lg text-gray-600">
            Conversational Interface
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {suggestions.map((suggestion, index) => (
            <button
              key={index}
              onClick={() => onSuggestionClick(suggestion.description)}
              className="p-6 bg-white border border-gray-200 rounded-xl hover:border-accent-500 hover:shadow-lg transition-all text-left group"
            >
              <div className="flex items-start gap-4">
                <div className="p-3 bg-accent-50 rounded-lg group-hover:bg-accent-100 transition-colors">
                  <suggestion.icon className="text-accent-600" size={24} />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-800 mb-1">
                    {suggestion.title}
                  </h3>
                  <p className="text-sm text-gray-600">
                    {suggestion.description}
                  </p>
                </div>
              </div>
            </button>
          ))}
        </div>

        <div className="mt-8 text-center text-sm text-gray-500">
          <p>Powered by LangChain + Groq with MongoDB integration</p>
        </div>
      </div>
    </div>
  );
}

