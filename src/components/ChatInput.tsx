import { useState, useRef, useEffect } from 'react';
import { Send, Paperclip, Mic, X, Image as ImageIcon } from 'lucide-react';

export interface FileAttachment {
  id: string;
  name: string;
  type: 'image' | 'audio' | 'file';
  url: string;
  file: File;
}

interface ChatInputProps {
  onSend: (message: string, attachments?: FileAttachment[]) => void;
  disabled?: boolean;
}

export default function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [message, setMessage] = useState('');
  const [attachments, setAttachments] = useState<FileAttachment[]>([]);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = textareaRef.current.scrollHeight + 'px';
    }
  }, [message]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if ((message.trim() || attachments.length > 0) && !disabled) {
      onSend(message.trim(), attachments);
      setMessage('');
      setAttachments([]);
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleFileSelect = (files: FileList | null) => {
    if (!files) return;

    const newAttachments: FileAttachment[] = [];

    Array.from(files).forEach(file => {
      let type: 'image' | 'audio' | 'file' = 'file';

      if (file.type.startsWith('image/')) {
        type = 'image';
      } else if (file.type.startsWith('audio/')) {
        type = 'audio';
      }

      const url = URL.createObjectURL(file);

      newAttachments.push({
        id: `${Date.now()}-${file.name}`,
        name: file.name,
        type,
        url,
        file
      });
    });

    setAttachments(prev => [...prev, ...newAttachments]);
  };

  const removeAttachment = (id: string) => {
    const attachment = attachments.find(a => a.id === id);
    if (attachment) {
      URL.revokeObjectURL(attachment.url);
    }
    setAttachments(prev => prev.filter(a => a.id !== id));
  };

  return (
    <div className="border-t border-gray-200 bg-white px-4 py-4">
      <form onSubmit={handleSubmit} className="max-w-4xl mx-auto">
        {attachments.length > 0 && (
          <div className="mb-3 flex flex-wrap gap-2">
            {attachments.map(attachment => (
              <div
                key={attachment.id}
                className="relative group"
              >
                {attachment.type === 'image' ? (
                  <div className="relative">
                    <img
                      src={attachment.url}
                      alt={attachment.name}
                      className="h-20 w-20 object-cover rounded-lg border-2 border-gray-200"
                    />
                    <button
                      type="button"
                      onClick={() => removeAttachment(attachment.id)}
                      className="absolute -top-2 -right-2 p-1 bg-red-500 text-white rounded-full hover:bg-red-600 transition-colors shadow-lg"
                    >
                      <X size={12} />
                    </button>
                  </div>
                ) : (
                  <div className="relative flex items-center gap-2 p-2 pr-8 bg-gray-100 border-2 border-gray-200 rounded-lg">
                    <ImageIcon size={16} className="text-accent-600" />
                    <span className="text-sm text-gray-700 max-w-[100px] truncate">
                      {attachment.name}
                    </span>
                    <button
                      type="button"
                      onClick={() => removeAttachment(attachment.id)}
                      className="absolute -top-2 -right-2 p-1 bg-red-500 text-white rounded-full hover:bg-red-600 transition-colors shadow-lg"
                    >
                      <X size={12} />
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        <div className="relative flex items-end gap-2 bg-gray-100 rounded-2xl p-2 focus-within:ring-2 focus-within:ring-accent-500 transition-all">
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept="image/*,audio/*"
            onChange={(e) => handleFileSelect(e.target.files)}
            className="hidden"
          />

          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="p-2 text-gray-500 hover:text-accent-600 hover:bg-gray-200 rounded-lg transition-colors"
            title="Attach file"
          >
            <Paperclip size={20} />
          </button>

          <textarea
            ref={textareaRef}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask Aristotle-I anything..."
            disabled={disabled}
            className="flex-1 bg-transparent border-none outline-none resize-none max-h-32 py-2 px-2 text-gray-800 placeholder-gray-500 disabled:opacity-50"
            rows={1}
          />

          <button
            type="button"
            className="p-2 text-gray-500 hover:text-accent-600 hover:bg-gray-200 rounded-lg transition-colors"
            title="Voice input"
          >
            <Mic size={20} />
          </button>

          <button
            type="submit"
            disabled={(!message.trim() && attachments.length === 0) || disabled}
            className="p-2 bg-accent-500 text-white rounded-lg hover:bg-accent-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-md"
            title="Send message"
          >
            <Send size={20} />
          </button>
        </div>
        <p className="text-xs text-gray-500 text-center mt-2">
          Aristotle-I can make mistakes. Consider checking important information.
        </p>
      </form>
    </div>
  );
}
