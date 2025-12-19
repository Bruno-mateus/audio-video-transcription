import os
import sys
import json
import time
from transcriber import extract_audio, transcribe_with_gemini
from markdown_pdf import MarkdownPdf, Section

VIDEOS_DIR = "videos"

def list_videos():
    if not os.path.exists(VIDEOS_DIR):
        print(f"Diretório '{VIDEOS_DIR}' não encontrado. Criando...")
        os.makedirs(VIDEOS_DIR)
        return []
    
    files = [f for f in os.listdir(VIDEOS_DIR) if f.lower().endswith(('.mp4', '.mkv', '.avi', '.mov', '.flv'))]
    return sorted(files)

def main():
    print("Bem-vindo ao Extrator e Transcritor de Vídeos via Gemini AI!")
    
    while True:
        videos = list_videos()
        
        if not videos:
            print(f"\nNenhum vídeo encontrado na pasta '{VIDEOS_DIR}'.")
            print("Por favor, adicione arquivos de vídeo nesta pasta.")
            try:
                choice = input("\nPressione Enter para atualizar a lista ou digite 0 para sair: ")
                if choice == "0":
                    break
                continue
            except KeyboardInterrupt:
                break

        print("\nQual vídeo deseja escolher ?")
        for idx, video in enumerate(videos, 1):
            print(f" {idx} - {video}")
        print(" 0 - Sair")

        try:
            choice = input("\n> ")
            if not choice.isdigit():
                 print("Por favor, digite um número válido.")
                 continue
            
            choice_idx = int(choice)
            
            if choice_idx == 0:
                print("Saindo...")
                break
            
            if choice_idx < 1 or choice_idx > len(videos):
                print("Opção inválida.")
                continue

            selected_video = videos[choice_idx - 1]
            video_path = os.path.join(VIDEOS_DIR, selected_video)
            audio_path = os.path.join(VIDEOS_DIR, f"{os.path.splitext(selected_video)[0]}.mp3")
            json_output_path = os.path.join(VIDEOS_DIR, f"{os.path.splitext(selected_video)[0]}.json")
            
            print("Transcrevendo aguarde")
            
        
            try:
               
                extract_audio(video_path, audio_path)
            except Exception as e:
                print(f"Erro ao extrair áudio: {e}")
                continue

            # transcrever
            try:
                result = transcribe_with_gemini(audio_path)
                
                # JSON
                with open(json_output_path, "w", encoding="utf-8") as f:
                    json.dump(result, f, indent=4, ensure_ascii=False)
                
                #  Markdown
                md_output_path = os.path.join(VIDEOS_DIR, f"{os.path.splitext(selected_video)[0]}.md")
                md_content = f"# {result.get('title')}\n\n"
                md_content += f"## Content\n{result.get('content')}\n\n"
                md_content += f"## Analysis\n{result.get('analysis')}\n\n"
                md_content += "## Topics\n"
                for topic in result.get('topics', []):
                    md_content += f"- {topic}\n"
                
                with open(md_output_path, "w", encoding="utf-8") as f:
                    f.write(md_content)

                print(f"\nSucesso! Transcrição salva em:")
                print(f" - JSON: {json_output_path}")
                print(f" - Markdown: {md_output_path}")
                print(f" - PDF: {pdf_output_path}")
              
            except Exception as e:
                 print(f"Erro na transcrição: {e}")
            
         
            time.sleep(2)

        except KeyboardInterrupt:
            print("\nOperação cancelada pelo usuário.")
            break
        except Exception as e:
            print(f"\nOcorreu um erro inesperado: {e}")

if __name__ == "__main__":
    main()
