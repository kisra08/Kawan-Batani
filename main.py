import numpy as np
from kivy.utils import platform

class TFLiteAndroidModel:
    def __init__(self, model_path):
        self.model_path = model_path
        if platform == 'android':
            from jnius import autoclass
            File = autoclass('java.io.File')
            Interpreter = autoclass('org.tensorflow.lite.Interpreter')
            
            model_file = File(self.model_path)
            self.interpreter = Interpreter(model_file)
        else:
            # Fallback jika dijalankan di Windows/Linux saat pengujian lokal
            import tensorflow as tf
            self.interpreter = tf.lite.Interpreter(model_path=self.model_path)
            self.interpreter.allocate_tensors()

    def predict(self, input_data):
        # Pastikan input_data bertipe float32 dengan bentuk (1, tinggi, lebar, 3)
        input_data = np.array(input_data, dtype=np.float32)
        
        if platform == 'android':
            from jnius import autoclass
            ByteBuffer = autoclass('java.nio.ByteBuffer')
            ByteOrder = autoclass('java.nio.ByteOrder')
            
            # Siapkan buffer input
            input_bytes = input_data.tobytes()
            in_buffer = ByteBuffer.allocateDirect(len(input_bytes))
            in_buffer.order(ByteOrder.nativeOrder())
            in_buffer.put(input_bytes)
            in_buffer.rewind()
            
            # Siapkan array output sesuai jumlah kelas penyakit kentang (misal: 3 kelas)
            # Ubah angka 3 di bawah ini jika jumlah kelas model Mamak berbeda
            num_classes = 3
            output_array = [[0.0] * num_classes]
            
            self.interpreter.run(in_buffer, output_array)
            return np.array(output_array[0])
        else:
            input_details = self.interpreter.get_input_details()
            output_details = self.interpreter.get_output_details()
            self.interpreter.set_tensor(input_details[0]['index'], input_data)
            self.interpreter.invoke()
            return self.interpreter.get_tensor(output_details[0]['index'])[0]