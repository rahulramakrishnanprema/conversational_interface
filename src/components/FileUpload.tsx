import { useRef, useState } from 'react';
import { X, Image as ImageIcon, Volume2, FileText } from 'lucide-react';

export interface FileAttachment {
  id: string;
  name: string;
  type: 'image' | 'audio' | 'file';
  url: string;
  file: File;
}

interface FileUploadProps {
  attachments: FileAttachment[];
  onAttachmentsChange: (attachments: FileAttachment[]) => void;
}

export default function FileUpload({ attachments, onAttachmentsChange }: FileUploadProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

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

    onAttachmentsChange([...attachments, ...newAttachments]);
  };

  const removeAttachment = (id: string) => {
    const attachment = attachments.find(a => a.id === id);
    if (attachment) {
      URL.revokeObjectURL(attachment.url);
    }
    onAttachmentsChange(attachments.filter(a => a.id !== id));
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    handleFileSelect(e.dataTransfer.files);
  };

  const getFileIcon = (type: string) => {
    switch (type) {
      case 'image':
        return <ImageIcon size={16} className="text-accent-600" />;
      case 'audio':
        return <Volume2 size={16} className="text-accent-600" />;
      default:
        return <FileText size={16} className="text-accent-600" />;
    }
  };

  return (
    <div>
      <input
        ref={fileInputRef}
        type="file"
        multiple
        accept="image/*,audio/*"
        onChange={(e) => handleFileSelect(e.target.files)}
        className="hidden"
      />

      {attachments.length > 0 && (
        <div className="mb-2 space-y-2">
          {attachments.map(attachment => (
            <div
              key={attachment.id}
              className="flex items-center gap-2 p-2 bg-gray-100 rounded-lg group"
            >
              {attachment.type === 'image' ? (
                <img
                  src={attachment.url}
                  alt={attachment.name}
                  className="w-12 h-12 object-cover rounded"
                />
              ) : (
                <div className="w-12 h-12 flex items-center justify-center bg-white rounded border border-gray-200">
                  {getFileIcon(attachment.type)}
                </div>
              )}

              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-700 truncate">
                  {attachment.name}
                </p>
                <p className="text-xs text-gray-500">
                  {(attachment.file.size / 1024).toFixed(1)} KB
                </p>
              </div>

              <button
                onClick={() => removeAttachment(attachment.id)}
                className="p-1 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded transition-colors"
                title="Remove"
              >
                <X size={16} />
              </button>
            </div>
          ))}
        </div>
      )}

      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`border-2 border-dashed rounded-lg p-4 text-center cursor-pointer transition-colors ${
          isDragging
            ? 'border-accent-500 bg-accent-50'
            : 'border-gray-300 hover:border-accent-400 hover:bg-gray-50'
        }`}
      >
        <div className="flex flex-col items-center gap-2">
          <div className="flex gap-2">
            <ImageIcon size={24} className="text-gray-400" />
            <Volume2 size={24} className="text-gray-400" />
          </div>
          <p className="text-sm text-gray-600">
            Click or drag files here to upload
          </p>
          <p className="text-xs text-gray-500">
            Supports images and audio files
          </p>
        </div>
      </div>
    </div>
  );
}
