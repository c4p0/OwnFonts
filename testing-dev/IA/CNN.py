import tensorflow as tf
from tensorflow.keras import layers, models
import numpy as np
import matplotlib.pyplot as plt

### Script para CNN (Glyphs como Imágenes)

# Configuración
IMG_SIZE = 64
LATENT_DIM = 128
BATCH_SIZE = 32

# Cargar dataset (ej: PNGs de glifos 64x64)
train_datagen = tf.keras.preprocessing.image.ImageDataGenerator(
    rescale=1./255,
    rotation_range=10,
    zoom_range=0.1
)

train_generator = train_datagen.flow_from_directory(
    'glyph_dataset/',
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    color_mode='grayscale',
    class_mode='input'
)

# Autoencoder Convolucional para generación
encoder = models.Sequential([
    layers.Input(shape=(IMG_SIZE, IMG_SIZE, 1)),
    layers.Conv2D(32, (3,3), activation='relu', padding='same', strides=2),
    layers.Conv2D(64, (3,3), activation='relu', padding='same', strides=2),
    layers.Flatten(),
    layers.Dense(LATENT_DIM)
])

decoder = models.Sequential([
    layers.Input(shape=(LATENT_DIM,)),
    layers.Dense(16*16*64),
    layers.Reshape((16, 16, 64)),
    layers.Conv2DTranspose(32, (3,3), activation='relu', padding='same', strides=2),
    layers.Conv2DTranspose(1, (3,3), activation='sigmoid', padding='same', strides=2)
])

autoencoder = models.Sequential([encoder, decoder])
autoencoder.compile(optimizer='adam', loss='mse')

# Entrenamiento
autoencoder.fit(
    train_generator,
    epochs=100,
    steps_per_epoch=len(train_generator)
)

# Generar nuevos glifos
def generate_glyph_cnn():
    random_latent = np.random.normal(size=(1, LATENT_DIM))
    generated = decoder.predict(random_latent)
    plt.imshow(generated[0], cmap='gray')
    plt.axis('off')
    plt.show()

generate_glyph_cnn()
