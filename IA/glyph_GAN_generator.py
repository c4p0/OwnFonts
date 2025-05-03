

###Generador de Glifos con GAN (Generative Adversarial Network)

import tensorflow as tf
from tensorflow.keras import layers, Model

# Configuración
latent_dim = 128  # Dimensión del espacio latente
img_shape = (64, 64, 1)  # Tamaño de los glifos (ej: 64x64 píxeles en escala de grises)

# === GENERADOR ===
def build_generator():
    model = tf.keras.Sequential([
        layers.Dense(256 * 8 * 8, input_dim=latent_dim),
        layers.Reshape((8, 8, 256)),
        layers.Conv2DTranspose(128, (4,4), strides=2, padding='same', activation='relu'),
        layers.Conv2DTranspose(64, (4,4), strides=2, padding='same', activation='relu'),
        layers.Conv2DTranspose(32, (4,4), strides=2, padding='same', activation='relu'),
        layers.Conv2D(1, (7,7), padding='same', activation='sigmoid')  # Capa final: glifo
    ])
    return model

# === DISCRIMINADOR ===
def build_discriminator():
    model = tf.keras.Sequential([
        layers.Conv2D(32, (3,3), strides=2, padding='same', input_shape=img_shape),
        layers.LeakyReLU(alpha=0.2),
        layers.Dropout(0.4),
        layers.Conv2D(64, (3,3), strides=2, padding='same'),
        layers.LeakyReLU(alpha=0.2),
        layers.Dropout(0.4),
        layers.Flatten(),
        layers.Dense(1, activation='sigmoid')  # Clasifica real vs. fake
    ])
    return model

# === GAN COMPLETA ===
class GAN(Model):
    def __init__(self, generator, discriminator):
        super(GAN, self).__init__()
        self.generator = generator
        self.discriminator = discriminator

    def compile(self, g_opt, d_opt, loss_fn):
        super(GAN, self).compile()
        self.g_opt = g_opt
        self.d_opt = d_opt
        self.loss_fn = loss_fn

    def train_step(self, real_images):
        batch_size = tf.shape(real_images)[0]
        
        # Entrena el discriminador
        noise = tf.random.normal(shape=(batch_size, latent_dim))
        generated_images = self.generator(noise)
        combined_images = tf.concat([generated_images, real_images], axis=0)
        labels = tf.concat([tf.zeros((batch_size, 1)), tf.ones((batch_size, 1))], axis=0)
        
        with tf.GradientTape() as tape:
            predictions = self.discriminator(combined_images)
            d_loss = self.loss_fn(labels, predictions)
        grads = tape.gradient(d_loss, self.discriminator.trainable_weights)
        self.d_opt.apply_gradients(zip(grads, self.discriminator.trainable_weights))
        
        # Entrena el generador
        noise = tf.random.normal(shape=(batch_size, latent_dim))
        misleading_labels = tf.ones((batch_size, 1))
        
        with tf.GradientTape() as tape:
            generated_images = self.generator(noise)
            predictions = self.discriminator(generated_images)
            g_loss = self.loss_fn(misleading_labels, predictions)
        grads = tape.gradient(g_loss, self.generator.trainable_weights)
        self.g_opt.apply_gradients(zip(grads, self.generator.trainable_weights))
        
        return {"d_loss": d_loss, "g_loss": g_loss}
