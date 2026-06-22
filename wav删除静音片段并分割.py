# 对音频文件进行剪辑，检测有声音片段，删除静音片段，并分别导出为单独的.wav文件
import os
import subprocess
import numpy as np
import soundfile as sf
import librosa
"""
python -m venv myenv
myenv\Scripts\python.exe -m pip install pyinstaller numpy librosa soundfile -i https://pypi.tuna.tsinghua.edu.cn/simple/
"""
def protect_tail_split_audio(input_path, output_folder, min_segment_duration=2.0, silence_threshold_db=-25, tail_protection=0.8):
    """
    保护语音尾音的音频分割
    参数:
        min_segment_duration: 最小片段时长(秒)
        silence_threshold_db: 静音检测分贝阈值
        tail_protection: 尾音保护时间(秒)，在检测到静音后额外保留的时间
    """
    try:
        print(f"处理文件: {input_path}")
        
        # 读取音频
        data, samplerate = sf.read(input_path)
        if data.ndim > 1:
            data = np.mean(data, axis=1)
        
        print(f"音频信息: 时长={len(data)/samplerate:.2f}s, 采样率={samplerate}Hz")
        print(f"尾音保护: {tail_protection}秒")
        
        # 转换为分贝
        epsilon = 1e-10
        data_abs = np.abs(data) + epsilon
        data_db = 20 * np.log10(data_abs)
        
        # 滑动窗口检测（窗口大小=50ms，更精细）
        window_size = int(0.05 * samplerate)
        tail_protection_samples = int(tail_protection * samplerate)
        
        # 检测每个窗口的能量状态
        window_energies = []
        for i in range(0, len(data), window_size):
            window = data[i:min(i+window_size, len(data))]
            if len(window) > 0:
                energy = np.sqrt(np.mean(window**2)) + epsilon
                window_db = 20 * np.log10(energy)
                window_energies.append(window_db)
        
        window_energies = np.array(window_energies)
        is_silent = window_energies < silence_threshold_db
        
        # 智能分段算法（保护尾音）
        segments = []
        segment_start = 0
        in_speech = False
        silence_counter = 0
        min_silence_windows = int(1.0 / 0.05)  # 至少1秒静音才分割
        
        for i in range(len(window_energies)):
            current_time = i * 0.05  # 窗口时间(秒)
            
            if not is_silent[i] and not in_speech:
                # 开始语音段
                in_speech = True
                segment_start = i * window_size
                silence_counter = 0
                print(f"语音开始: {current_time:.1f}s")
                
            elif in_speech:
                if is_silent[i]:
                    silence_counter += 1
                else:
                    silence_counter = 0  # 重置静音计数器
                
                # 只有当静音持续足够长时间才考虑分割
                if silence_counter >= min_silence_windows:
                    # 应用尾音保护：在静音开始点之前加上保护时间
                    silence_start_index = i - silence_counter
                    protected_end = min(
                        (silence_start_index + 1) * window_size + tail_protection_samples, 
                        len(data)
                    )
                    
                    segment_duration = (protected_end - segment_start) / samplerate
                    
                    if segment_duration >= min_segment_duration:
                        segments.append((segment_start, protected_end))
                        print(f"语音结束: {protected_end/samplerate:.1f}s (保护尾音{tail_protection}秒)")
                        print(f"  片段时长: {segment_duration:.1f}s")
                    
                    in_speech = False
                    silence_counter = 0
        
        # 处理最后一段
        if in_speech:
            segment_duration = (len(data) - segment_start) / samplerate
            if segment_duration >= min_segment_duration:
                segments.append((segment_start, len(data)))
                print(f"最后片段结束: {len(data)/samplerate:.1f}s")
                print(f"  片段时长: {segment_duration:.1f}s")
        
        # 合并可能重叠的片段（由于尾音保护）
        merged_segments = []
        if segments:
            merged_segments.append(segments[0])
            for i in range(1, len(segments)):
                prev_start, prev_end = merged_segments[-1]
                curr_start, curr_end = segments[i]
                
                if curr_start < prev_end:  # 有重叠，合并
                    merged_segments[-1] = (prev_start, max(prev_end, curr_end))
                    print(f"合并重叠片段")
                else:
                    merged_segments.append(segments[i])
        
        # 导出片段
        os.makedirs(output_folder, exist_ok=True)
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        
        if merged_segments:
            for i, (start, end) in enumerate(merged_segments):
                output_path = os.path.join(output_folder, f"{base_name}_part_{i+1}.wav")
                sf.write(output_path, data[start:end], samplerate)
                duration = (end - start) / samplerate
                print(f"✓ 保存片段 {i+1}: {duration:.1f}s")
        else:
            print("未检测到有效片段")
            
    except Exception as e:
        print(f"处理失败: {str(e)}")

def fine_tune_parameters(input_path):
    """精细调整参数"""
    print("=== 参数调优建议 ===")
    
    data, samplerate = sf.read(input_path)
    if data.ndim > 1:
        data = np.mean(data, axis=1)
    
    # 分析语音特性
    epsilon = 1e-10
    data_db = 20 * np.log10(np.abs(data) + epsilon)
    
    # 计算语音活动的能量分布
    speech_mask = data_db > -30  # 粗略的语音检测
    speech_energies = data_db[speech_mask]
    
    if len(speech_energies) > 0:
        tail_energy = np.percentile(speech_energies, 10)  # 语音尾部的能量水平
        print(f"语音尾部能量: {tail_energy:.1f}dB")
        print(f"建议静音阈值: {tail_energy - 5:.1f}dB 到 {tail_energy - 10:.1f}dB")
        print(f"建议尾音保护: 0.5秒 到 1.5秒")
    
    return tail_energy if len(speech_energies) > 0 else -25

   
def 检查原音频的采样率():
    # 检查原始音频文件夹中的文件采样率
    folder = r'H:\_训练样本\已后期\纯音频'
    for file in os.listdir(folder):
        if file.endswith('.wav'):
            y, sr = librosa.load(os.path.join(folder, file), sr=None)
            print(f'{file}: {sr} Hz')

if __name__ == "__main__":
    print("-> 请输入.wav的绝对路径 (例如C:\1.wav)")
    input_file = input()    # input_file = r"C:\1.wav"
    output_dir = r"output_segments"#文件夹
    print("\n"+"="*20+" 开始执行 "+"="*20+"\n")
    # 分析音频特性
    recommended_threshold = fine_tune_parameters(input_file)
    print("\n=== 开始分割（保护尾音）===")
    # 使用保护尾音的方案
    protect_tail_split_audio(
        input_path=input_file,
        output_folder=output_dir,
        min_segment_duration=1.0,   # 最小片段时长(秒)
        silence_threshold_db=recommended_threshold,  # 根据分析调整 - 静音检测分贝阈值
        tail_protection=0.5  # 尾音保护时间，在检测到静音后 额外保留的时间 建议0.5秒 到 1.5秒
    )
    print("\n"+"="*20+" 执行结束,见本目录下的output_segments "+"="*20+"\n")


def mp4转换wav_48k():
    input_dir = r"C:\Users\Dawn\Desktop\Ai训练模型"
    output_dir = r"C:\Users\Dawn\Desktop\Ai训练模型_48k"
    os.makedirs(output_dir, exist_ok=True)
    for file in os.listdir(input_dir):
        if file.endswith(".mp4"):
            input_path = os.path.join(input_dir, file)
            output_path = os.path.join(output_dir, f"{os.path.splitext(file)[0]}.wav")
            subprocess.run([
                "ffmpeg", "-i", input_path,
                "-ar", "48000",  # 设置采样率为48k
                output_path
            ])
     