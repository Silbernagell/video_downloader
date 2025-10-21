import yt_dlp
import os
import uuid
import app

def baixar_audio(url: str, task_id: str):
    """
    Baixa apenas o áudio de um vídeo usando yt-dlp.
    
    :param url: link do vídeo (YouTube, Twitter, etc. — yt-dlp suporta vários).
    :param saida: padrão de nome do arquivo de saída.
    """
    
    outtmpl = os.path.join(app.DOWNLOAD_DIR, "%(title)s.%(ext)s")

    def progresso(d):
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', '0%')
            app.progress_data[task_id] = percent
        elif d['status'] == 'finished':
            app.progress_data[task_id] = '100%'

    opcoes = {
        'format': 'bestaudio/best',      # escolhe o melhor áudio disponível
        'outtmpl': outtmpl,                # nome do arquivo de saída
        'writethumbnail': True,
        'progress_hooks': [progresso],
        'ffmpeg_location': r"C:\Users\Pichau\Downloads\ffmpeg-8.0-essentials_build\bin",
        'postprocessors': [
        {             # converte para mp3 (precisa do ffmpeg)
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'm4a',     # pode trocar para 'wav', 'm4a' etc.
            'preferredquality': '192',   # qualidade em kbps
        },
        {
            'key': 'FFmpegThumbnailsConvertor',
            'format': 'jpg',  # <—— força conversão para JPEG
        },
        {   # embute capa
            'key': 'EmbedThumbnail',
        },
        {   # insere metadados
            'key': 'FFmpegMetadata',
        }
    ],
        'quiet': False                   # mostra progresso no terminal
    }

    with yt_dlp.YoutubeDL(opcoes) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        final_file = os.path.splitext(filename)[0] + ".m4a"  # extensão final

        # Caso o yt-dlp tenha renomeado o arquivo (por causa do postprocessor)
        for f in os.listdir(app.DOWNLOAD_DIR):
            if f.startswith(filename):
                final_file = os.path.join(app.DOWNLOAD_DIR, f)
                break


    app.progress_data[task_id] = {"status": "done", "file": final_file}
    return final_file
        
        


'''if __name__ == "__main__":
    link = input("Digite a URL do vídeo: ")
    baixar_audio(link)
    print("Download de áudio concluído!")'''