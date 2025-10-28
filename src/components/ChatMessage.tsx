import { User, Bot, Copy, CheckCheck, Image as ImageIcon, Volume2 } from 'lucide-react';
import { Message } from '../types';
import { useState } from 'react';

interface ChatMessageProps {
  message: Message;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === 'user';

  const handleCopy = async () => {
    await navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`group py-6 px-4 ${isUser ? 'bg-white' : 'bg-gray-50'}`}>
      <div className="max-w-4xl mx-auto flex gap-4">
        <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
          isUser ? 'bg-gradient-to-br from-accent-500 to-accent-600 text-white shadow-md' : 'bg-gradient-to-br from-gray-800 to-gray-900 text-white shadow-md border border-accent-700'
        }`}>
          {isUser ? <User size={20} /> : <Bot size={20} />}
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1">
              <div className="font-semibold text-gray-800 mb-2">
                {isUser ? 'You' : 'Aristotle-I'}
              </div>
              <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap break-words">
                {message.content}
              </div>

              {message.attachments && message.attachments.length > 0 && (
                <div className="mt-3 space-y-2">
                  {message.attachments.map((attachment, idx) => (
                    <div key={idx}>
                      {attachment.type === 'image' && (
                        <div className="relative inline-block max-w-md rounded-lg overflow-hidden border border-gray-200 shadow-sm">
                          <img
                            src={attachment.url}
                            alt={attachment.name}
                            className="max-w-full h-auto"
                          />
                        </div>
                      )}
                      {attachment.type === 'audio' && (
                        <div className="flex items-center gap-2 p-3 bg-gray-100 rounded-lg border border-gray-200 max-w-md">
                          <Volume2 size={20} className="text-accent-600" />
                          <audio controls className="flex-1">
                            <source src={attachment.url} />
                          </audio>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            <button
              onClick={handleCopy}
              className="opacity-0 group-hover:opacity-100 p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-200 rounded transition-all"
              title="Copy message"
            >
              {copied ? <CheckCheck size={16} /> : <Copy size={16} />}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
