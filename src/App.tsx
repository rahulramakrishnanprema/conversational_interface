import { useState } from 'react';
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import ChatMessage from './components/ChatMessage';
import ChatInput from './components/ChatInput';
import WelcomeScreen from './components/WelcomeScreen';
import { useChat } from './hooks/useChat';
import { Menu, X } from 'lucide-react';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const {
    conversations,
    currentConversation,
    currentConversationId,
    isLoading,
    handleSendMessage,
    deleteConversation,
    selectConversation,
    startNewChat,
  } = useChat();

  const handleNewChat = () => {
    startNewChat();
    setSidebarOpen(false);
  };

  const handleSuggestionClick = (text: string) => {
    handleSendMessage(text);
  };

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      <Header onNewChat={handleNewChat} />

      <div className="flex-1 flex overflow-hidden relative">
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="absolute top-4 left-4 z-20 p-2 bg-white border border-gray-200 rounded-lg shadow-sm hover:bg-gray-50 transition-colors lg:hidden"
        >
          {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
        </button>

        <div className={`${sidebarOpen ? 'block' : 'hidden'} lg:block absolute lg:relative inset-y-0 left-0 z-10 lg:z-0`}>
          <Sidebar
            conversations={conversations}
            currentConversationId={currentConversationId}
            onSelectConversation={(id) => {
              selectConversation(id);
              setSidebarOpen(false);
            }}
            onDeleteConversation={deleteConversation}
            isOpen={true}
          />
        </div>

        <div className="flex-1 flex flex-col overflow-hidden">
          {!currentConversation || currentConversation.messages.length === 0 ? (
            <WelcomeScreen onSuggestionClick={handleSuggestionClick} />
          ) : (
            <div className="flex-1 overflow-y-auto">
              {currentConversation.messages.map((message) => (
                <ChatMessage key={message.id} message={message} />
              ))}
              {isLoading && (
                <div className="py-6 px-4 bg-gray-50">
                  <div className="max-w-4xl mx-auto flex gap-4">
                    <div className="w-10 h-10 rounded-full bg-gray-800 text-white flex items-center justify-center">
                      <span className="animate-pulse">AI</span>
                    </div>
                    <div className="flex-1">
                      <div className="font-semibold text-gray-800 mb-2">Aristotle-I</div>
                      <div className="flex gap-1">
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100"></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200"></div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          <ChatInput onSend={handleSendMessage} disabled={isLoading} />
        </div>
      </div>
    </div>
  );
}

export default App;
