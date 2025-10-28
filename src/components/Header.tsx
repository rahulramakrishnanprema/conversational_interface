import { MessageSquarePlus } from 'lucide-react';

interface HeaderProps {
  onNewChat: () => void;
}

export default function Header({ onNewChat }: HeaderProps) {
  return (
    <header className="bg-gradient-to-r from-gray-900 via-gray-800 to-gray-900 border-b border-accent-700 px-4 py-3 flex items-center justify-between sticky top-0 z-10 shadow-lg">
      <div className="flex items-center gap-3">
        <img
          src="/Aristotlei-logo.png"
          alt="Aristotle-I Logo"
          className="h-10 w-10 object-contain"
        />
        <h1 className="text-2xl font-bold text-white">Aristotle-I</h1>
      </div>

      <div className="flex items-center gap-2">
        <button
          onClick={onNewChat}
          className="flex items-center gap-2 px-4 py-2 bg-accent-500 text-white rounded-lg hover:bg-accent-600 transition-colors shadow-md hover:shadow-lg"
        >
          <MessageSquarePlus size={20} />
          <span className="hidden sm:inline">New Chat</span>
        </button>
      </div>
    </header>
  );
}
