
float biderketa_eskalarra (float *X, float *Y)
{
  // bi bektoreren biderketa eskalar
  // kode bektoriala
  // OSATZEKO
  int i;
  float bidesk = 0.0;
  __m512 vX, vY, v1, vakum;
  vakum = _mm512_setzero_ps ();

  for (i=0; i<N; i+=16)
  {
    vX = _mm512_load_ps (&X[i]);
    vY = _mm512_load_ps (&Y[i]);

    vakum = _mm512_fmadd_ps (vX, vY, vakum);
  }

  bidesk = _mm512_reduce_add_ps (vakum);
  
  return (bidesk);
}