#include <stdio.h>
#include <stdlib.h>
typedef enum {
  u = 0, 
  a = 1, 
  b = 2} errorType;
void decode(char* s);
void errorHandler(errorType e);

int main(int argc, char** argv){
  FILE* readMe;
  FILE* writeMe;

  readMe = fopen(argv[1], "r");
  if (readMe == NULL){
    fprintf(stdout, "error opening file");
    return 1;
  }

  writeMe = fopen(argv[2], "wb");
  if (writeMe == NULL){
    fprintf(stdout, "error opening file");
    return 1;
  }

  int buffL = 255;
  char buff[buffL];
  while (fgets(buff, buffL, readMe)){
    decode(buff);
  }
  
  
  fclose(readMe);
  fclose(writeMe);
  return 0;
}

void decode(char* s){
  char* opcode;
  readUntilSpace(s, opcode);
}

