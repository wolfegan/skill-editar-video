# Ferramentas (todas gratuitas)

| Ferramenta | Papel na edição | Instalação |
|---|---|---|
| **FFmpeg** | Cortes, zoom (crop do 4K), velocidade, tratamento de áudio, conversão e medição de loudness | Win: `winget install Gyan.FFmpeg` · Mac: `brew install ffmpeg` · Linux: `apt install ffmpeg` |
| **Whisper** (openai-whisper) | Transcreve com o tempo de cada palavra: base das legendas e das âncoras de animação | `pip install -U openai-whisper` (usa o FFmpeg) |
| **HyperFrames** | Motion graphics feitos em HTML/CSS/GSAP e renderizados quadro a quadro em vídeo | `npm install -g hyperframes` (precisa do Node.js) |
| **Node.js** | Roda o HyperFrames | Win: `winget install OpenJS.NodeJS.LTS` · Mac: `brew install node` |
| **yt-dlp** | Baixa vídeos de referência (YouTube, Instagram, TikTok…) para estudar | `pip install -U yt-dlp` |
| **OpenCV** | Detecta o rosto para centralizar o zoom e o plano aberto | `pip install "opencv-python-headless<5"` (a versão 5 removeu o detector usado) |
| **NumPy** | Medições de sincronia no `verificar.py` | `pip install numpy` |
| **GSAP** | Biblioteca de animação (já vem em `assets/motion/lib`) | nada a fazer |
| **Fonte Inter** | Tipografia padrão (já vem em `assets/motion/fonts`) | nada a fazer |

`scripts/verificar_ferramentas.py --instalar` faz tudo isso automaticamente. Depois de instalar FFmpeg ou Node, feche e reabra o terminal para o PATH atualizar.

**Desempenho:**
- **Sem placa NVIDIA:** o Whisper roda na CPU. O modelo `small` é o melhor equilíbrio (cerca de 1 min por vídeo de 20 s). Use `medium` só se a transcrição errar muito.
- **Pouca RAM:** cada worker do HyperFrames abre um Chrome (cerca de 256 MB). Com 8 GB de RAM, use `--workers 2`.

## Comandos para aprender (mostre ao usuário quando ele quiser entender)

```bash
# ver informações de um vídeo (resolução, fps, duração, codec)
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate -show_entries format=duration video.mp4

# cortar de 5s a 12s sem perder qualidade (re-encode preciso)
ffmpeg -ss 5 -i bruto.mov -t 7 -c:v libx264 -crf 16 -c:a aac corte.mp4

# zoom de 1.5x no centro (crop + escala) para 1080x1920
ffmpeg -i bruto.mov -vf "crop=iw/1.5:ih/1.5,scale=1080:1920" zoom.mp4

# achar pausas (silêncio abaixo de -35 dB por mais de 0,3 s)
ffmpeg -i bruto.mov -af silencedetect=noise=-35dB:d=0.3 -f null -

# acelerar 10% mantendo a voz natural
ffmpeg -i in.mp4 -vf "setpts=PTS/1.1" -af "atempo=1.1" out.mp4

# medir volume (LUFS) — redes sociais usam cerca de -14
ffmpeg -i video.mp4 -af ebur128 -f null -

# transcrever com tempo por palavra
whisper bruto.mov --language pt --model small --word_timestamps True --output_format json

# baixar uma referência
yt-dlp -f "bv*[height<=1920]+ba/b" --merge-output-format mp4 "https://..."

# folha de contato (1 quadro por segundo, em grade)
ffmpeg -i ref.mp4 -vf "fps=1,scale=200:-2,tile=8x4" -frames:v 1 folha.png

# HyperFrames: validar, tirar fotos de momentos, renderizar
hyperframes lint
hyperframes snapshot --at 1.5,4,8 -o snaps
hyperframes render --fps 60 -o final.mp4
```
