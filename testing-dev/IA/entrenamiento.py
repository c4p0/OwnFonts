# Dataset de ejemplo (ajusta a tus glifos)
# Asume que tienes un dataset de imágenes de glifos (ej: (num_samples, 64, 64, 1))
# (dataset = tf.data.Dataset.from_tensor_slices(glifos).batch(64))

# Instancia modelos
generator = build_generator()
discriminator = build_discriminator()
gan = GAN(generator, discriminator)

encoder = build_encoder()
decoder = build_decoder()
vae = VAE(encoder, decoder)

# Compila
gan.compile(
    g_opt=tf.keras.optimizers.Adam(0.0002, 0.5),
    d_opt=tf.keras.optimizers.Adam(0.0002, 0.5),
    loss_fn=tf.keras.losses.BinaryCrossentropy()
)

vae.compile(optimizer=tf.keras.optimizers.Adam())

# Entrena (ejemplo)
gan.fit(dataset, epochs=100, batch_size=32)
vae.fit(dataset, epochs=50, batch_size=32)

# Genera nuevos glifos con la GAN
noise = tf.random.normal(shape=(1, latent_dim))
generated_glyph = generator.predict(noise)

# Genera con el VAE
latent_sample = tf.random.normal(shape=(1, latent_dim))
generated_glyph_vae = decoder.predict(latent_sample)
